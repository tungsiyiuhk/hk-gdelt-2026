#!/usr/bin/env python3
"""Download GDELT 1.0 daily event files, unzip the CSV, filter for Hong Kong.

The raw GDELT daily archive is a ZIP containing one tab-separated
``YYYYMMDD.export.CSV``. This script:
  1. downloads the ZIP from data.gdeltproject.org,
  2. verifies the MD5 in the manifest,
  3. extracts the CSV with Python's zipfile,
  4. runs ``filter2.awk`` on the extracted CSV,
  5. writes the filtered rows to ``daily/`` and the stats to ``stats/``.

The raw ZIPs and CSVs are intentionally not committed; they are large and
are fully reproducible from the public GDELT archive. See README/METHODOLOGY.
"""
import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from threading import Lock

import requests

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MANIFEST = ROOT / "data" / "manifests" / "dates_main.txt"
DEFAULT_DAILY = ROOT / "data" / "daily"
DEFAULT_STATS = ROOT / "data" / "stats"
DEFAULT_TMP = ROOT / "data" / "tmp"
DEFAULT_AWK = ROOT / "scripts" / "filter2.awk"
URL = "https://data.gdeltproject.org/events/{date}.export.CSV.zip"


def md5_of(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def download(url, dest, timeout):
    last = None
    for attempt in range(1, 4):
        try:
            with requests.get(url, stream=True, timeout=timeout) as r:
                r.raise_for_status()
                with open(dest, "wb") as f:
                    for chunk in r.iter_content(1024 * 1024):
                        if chunk:
                            f.write(chunk)
            return
        except Exception as e:  # retry transient network errors
            last = e
            time.sleep(2 * attempt)
    raise last


def process(date, expected_md5, opts, log_lock, fail_lock):
    daily = Path(opts.daily_dir) / (date + ".tsv")
    stats = Path(opts.stats_dir) / (date + ".tsv")
    if stats.exists() and not opts.force:
        return {"date": date, "status": "skip", "bytes": 0}
    tmp = Path(opts.tmp_dir)
    tmp.mkdir(parents=True, exist_ok=True)
    daily.parent.mkdir(parents=True, exist_ok=True)
    stats.parent.mkdir(parents=True, exist_ok=True)
    zip_path = tmp / (date + ".export.CSV.zip")
    csv_path = tmp / (date + ".export.CSV")
    daily_tmp = daily.parent / (date + ".tsv.tmp")
    stats_tmp = stats.parent / (date + ".tsv.tmp")
    for p in (zip_path, csv_path, daily_tmp, stats_tmp):
        try:
            p.unlink()
        except FileNotFoundError:
            pass
    try:
        download(URL.format(date=date), zip_path, opts.timeout)
        if expected_md5 and expected_md5 not in ("-", ""):
            actual = md5_of(zip_path)
            if actual != expected_md5:
                raise RuntimeError(f"md5 mismatch expected={expected_md5} actual={actual}")
        size = zip_path.stat().st_size
        with zipfile.ZipFile(zip_path) as z:
            members = [n for n in z.namelist() if n.lower().endswith(".csv")]
            if not members:
                raise RuntimeError("no CSV inside ZIP")
            z.extract(members[0], tmp)
            extracted = tmp / members[0]
        # Filter the extracted CSV, not the ZIP.
        with open(extracted, "rb") as fin, open(daily_tmp, "wb") as fout:
            r = subprocess.run(
                ["awk", "-f", str(opts.awk),
                 "-v", f"filedate={date}", "-v", f"zipsize={size}",
                 "-v", "md5ok=1", "-v", f"statfile={stats_tmp}"],
                stdin=fin, stdout=fout, stderr=subprocess.PIPE,
            )
        if r.returncode != 0 or not stats_tmp.exists():
            raise RuntimeError("awk filter failed: " + r.stderr.decode("utf-8", "replace")[:300])
        os.replace(daily_tmp, daily)
        os.replace(stats_tmp, stats)
        if not opts.keep_csv:
            try:
                extracted.unlink()
            except FileNotFoundError:
                pass
        try:
            zip_path.unlink()
        except FileNotFoundError:
            pass
        return {"date": date, "status": "ok", "bytes": size}
    except Exception as e:
        msg = str(e).replace("\n", " ")[:300]
        with log_lock:
            print(f"ERROR {date}: {msg}", flush=True)
        with fail_lock:
            with open(opts.failures, "a") as f:
                f.write(f"{date}\t{msg}\n")
        for p in (zip_path, daily_tmp, stats_tmp):
            try:
                p.unlink()
            except FileNotFoundError:
                pass
        if not opts.keep_csv:
            try:
                csv_path.unlink()
            except FileNotFoundError:
                pass
        return {"date": date, "status": "error", "bytes": 0}


def main():
    ap = argparse.ArgumentParser(description="Download and filter GDELT 1.0 daily event files.")
    ap.add_argument("--manifest", default=str(DEFAULT_MANIFEST),
                    help="TSV with date, zip_size, md5 (default: data/manifests/dates_main.txt)")
    ap.add_argument("--daily-dir", default=str(DEFAULT_DAILY))
    ap.add_argument("--stats-dir", default=str(DEFAULT_STATS))
    ap.add_argument("--tmp-dir", default=str(DEFAULT_TMP))
    ap.add_argument("--awk", default=str(DEFAULT_AWK))
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--limit", type=int, default=0, help="process only the first N manifest rows")
    ap.add_argument("--force", action="store_true", help="re-download even if stats already exist")
    ap.add_argument("--keep-csv", action="store_true", help="keep the extracted raw CSV in the tmp dir")
    ap.add_argument("--failures", default=None, help="TSV for failed dates (default: tmp/fetch_gdelt_failures.tsv)")
    opts = ap.parse_args()
    Path(opts.daily_dir).mkdir(parents=True, exist_ok=True)
    Path(opts.stats_dir).mkdir(parents=True, exist_ok=True)
    Path(opts.tmp_dir).mkdir(parents=True, exist_ok=True)
    if opts.failures is None:
        opts.failures = str(Path(opts.tmp_dir) / "fetch_gdelt_failures.tsv")
    rows = []
    with open(opts.manifest) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split("\t") if "\t" in line else line.split()
            date = parts[0]
            md5 = parts[2] if len(parts) > 2 else ""
            rows.append((date, md5))
    if opts.limit:
        rows = rows[: opts.limit]
    log_lock, fail_lock = Lock(), Lock()
    t0 = time.time()
    done = errors = total = 0
    print(f"START dates={len(rows)} workers={opts.workers} manifest={opts.manifest}", flush=True)
    with ThreadPoolExecutor(max_workers=opts.workers) as ex:
        futures = [ex.submit(process, d, m, opts, log_lock, fail_lock) for d, m in rows]
        for fut in as_completed(futures):
            res = fut.result()
            done += 1
            if res["status"] == "error":
                errors += 1
            total += res["bytes"]
            print(f"[{done}/{len(rows)}] {res['date']} {res['status']} "
                  f"{res['bytes'] / 1e6:.1f}MB total={total / 1e9:.1f}GB", flush=True)
    print(f"FINISH done={done} errors={errors} bytes={total} seconds={time.time() - t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
