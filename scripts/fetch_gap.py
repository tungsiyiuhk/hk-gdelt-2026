#!/usr/bin/env python3
"""Fill missing GDELT 1.0 days from GDELT 2.0 15-minute export files.

The gap plan is a TSV: date, HHMMSS, zip_size, md5, url. Each 15-minute ZIP
contains a 61-field CSV. This script downloads and verifies the chunks,
extracts the CSV with Python's zipfile, and runs ``filter_g20.awk`` to convert
the 61-field records to the 58-field schema used by the rest of the project.
"""
import argparse
import hashlib
import os
import subprocess
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from threading import Lock

import requests

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PLAN = ROOT / "data" / "manifests" / "gap_plan.tsv"
DEFAULT_DAILY = ROOT / "data" / "daily"
DEFAULT_STATS = ROOT / "data" / "stats"
DEFAULT_TMP = ROOT / "data" / "tmp" / "gap"
DEFAULT_AWK = ROOT / "scripts" / "filter_g20.awk"
DEFAULT_COVERAGE = ROOT / "data" / "manifests" / "gap_coverage.tsv"


def md5_of(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch_chunk(item, daydir, timeout):
    ts, size, md5, url = item
    daydir = Path(daydir)
    daydir.mkdir(parents=True, exist_ok=True)
    zip_path = daydir / (ts + ".zip")
    csv_path = daydir / (ts + ".export.CSV")
    for p in (zip_path, csv_path):
        try:
            p.unlink()
        except FileNotFoundError:
            pass
    last = None
    for attempt in range(1, 4):
        try:
            with requests.get(url, stream=True, timeout=timeout) as r:
                r.raise_for_status()
                with open(zip_path, "wb") as f:
                    for chunk in r.iter_content(1024 * 1024):
                        if chunk:
                            f.write(chunk)
            if md5_of(zip_path) != md5:
                raise RuntimeError("md5 mismatch")
            with zipfile.ZipFile(zip_path) as z:
                members = [n for n in z.namelist() if n.lower().endswith(".csv")]
                if not members:
                    raise RuntimeError("no CSV inside ZIP")
                z.extract(members[0], daydir)
                extracted = daydir / members[0]
            if extracted != csv_path:
                os.replace(extracted, csv_path)
            try:
                zip_path.unlink()
            except FileNotFoundError:
                pass
            return {"ts": ts, "status": "ok", "bytes": size, "csv": str(csv_path)}
        except Exception as e:
            last = e
            time.sleep(2 * attempt)
    for p in (zip_path, csv_path):
        try:
            p.unlink()
        except FileNotFoundError:
            pass
    return {"ts": ts, "status": "error", "bytes": 0, "error": str(last)}


def main():
    ap = argparse.ArgumentParser(description="Fill missing days with GDELT 2.0 15-minute files.")
    ap.add_argument("--plan", default=str(DEFAULT_PLAN))
    ap.add_argument("--daily-dir", default=str(DEFAULT_DAILY))
    ap.add_argument("--stats-dir", default=str(DEFAULT_STATS))
    ap.add_argument("--tmp-dir", default=str(DEFAULT_TMP))
    ap.add_argument("--awk", default=str(DEFAULT_AWK))
    ap.add_argument("--coverage", default=str(DEFAULT_COVERAGE))
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--timeout", type=int, default=120)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--force", action="store_true")
    opts = ap.parse_args()
    Path(opts.daily_dir).mkdir(parents=True, exist_ok=True)
    Path(opts.stats_dir).mkdir(parents=True, exist_ok=True)
    Path(opts.tmp_dir).mkdir(parents=True, exist_ok=True)
    plan = {}
    with open(opts.plan) as f:
        for line in f:
            line = line.rstrip("\n")
            if not line:
                continue
            date, tm, size, md5, url = line.split("\t")
            plan.setdefault(date, []).append((date + tm, int(size), md5, url))
    dates = sorted(plan)
    if opts.limit:
        dates = dates[: opts.limit]
    log_lock = Lock()
    with open(opts.coverage, "w") as f:
        f.write("date\tchunks\texpected_chunks\tzip_bytes\tstatus\tfirst_time\tlast_time\n")
    print(f"START dates={len(dates)} chunks={sum(len(plan[d]) for d in dates)} workers={opts.workers}", flush=True)
    for date in dates:
        stats = Path(opts.stats_dir) / (date + ".tsv")
        if stats.exists() and not opts.force:
            print(f"SKIP {date} (stats exists)", flush=True)
            continue
        items = plan[date]
        daydir = Path(opts.tmp_dir) / date
        total = ok = 0
        csvs = []
        with ThreadPoolExecutor(max_workers=opts.workers) as ex:
            futs = [ex.submit(fetch_chunk, it, daydir, opts.timeout) for it in items]
            for fut in as_completed(futs):
                res = fut.result()
                if res["status"] == "ok":
                    ok += 1
                    total += res["bytes"]
                    csvs.append(res["csv"])
                else:
                    print(f"ERROR {date} {res.get('ts')} {res.get('error')}", flush=True)
        if ok == 0:
            with open(opts.coverage, "a") as f:
                f.write(f"{date}\t0\t96\t0\tfail\t-\t-\n")
            print(f"FAIL {date} no chunks", flush=True)
            continue
        csvs.sort()
        daily_tmp = Path(opts.daily_dir) / (date + ".tsv.tmp")
        stats_tmp = Path(opts.stats_dir) / (date + ".tsv.tmp")
        with open(daily_tmp, "wb") as fout:
            r = subprocess.run(
                ["awk", "-f", str(opts.awk),
                 "-v", f"filedate={date}", "-v", f"zipsize={total}", "-v", "md5ok=1",
                 "-v", f"statfile={stats_tmp}", *csvs],
                stdout=fout, stderr=subprocess.PIPE,
            )
        if r.returncode != 0 or not stats_tmp.exists():
            with open(opts.coverage, "a") as f:
                f.write(f"{date}\t{ok}\t96\t{total}\tfail_filter\t-\t-\n")
            print(f"FAIL {date} filter rc={r.returncode} {r.stderr.decode('utf-8','replace')[:200]}", flush=True)
            continue
        os.replace(daily_tmp, Path(opts.daily_dir) / (date + ".tsv"))
        os.replace(stats_tmp, stats)
        first = items[0][0][-6:]
        last = items[-1][0][-6:]
        with open(opts.coverage, "a") as f:
            f.write(f"{date}\t{ok}\t96\t{total}\tok\t{first}\t{last}\n")
        print(f"DONE {date} chunks={ok}/{len(items)} bytes={total}", flush=True)
    print("FINISH", flush=True)


if __name__ == "__main__":
    main()
