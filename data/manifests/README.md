# GDELT manifests

呢個資料夾係下載同覆蓋率審計用嘅清單。

| 檔案 | 內容 |
|---|---|
| `dates_main.txt` | 3,618 個 GDELT 1.0 每日檔：`date<TAB>zip_size<TAB>md5` |
| `dates_main_original_stale_md5.txt` | 官方索引原本嘅 2023-03-22 stale MD5（留作審計） |
| `gap_plan.tsv` | 3 個 gap 日、212 個 GDELT 2.0 15 分鐘檔：`date<TAB>time<TAB>size<TAB>md5<TAB>url` |
| `gap_coverage.tsv` | 3 個 gap 日實際 chunks / expected chunks / zip bytes / status / first／last time |
| `missing_dates.txt` | 20 個 GDELT 1.0 完全冇檔嘅日期 |

## 日期數目

- GDELT 1.0 每日檔：3,618 個（2017-01-01 至 2026-12-17，扣掉 20 個 404）。
- GDELT 2.0 補檔：3 日（2022-11-10、2023-03-23、2025-06-14）。
- 分析期間日曆日數：3,638 日（2017-01-01 至 2026-12-17）。
- 20 個 `missing_dates.txt`：17 日係 2025-06-15 至 2025-07-01（完全冇檔），
  另外 3 日係有 GDELT 2.0 部分補檔嘅 gap 日。
- 最終：3,621 日有數據（3,618 + 3），17 日全缺；3 日部分覆蓋。

## 2023-03-22 MD5 例外

GDELT 官方 `md5sums` 索引對 2023-03-22 嘅值同實際檔案唔符。實際檔案：

- MD5：`a246cae99ab87a045c231a61808b25fb`
- 大小：4,223,243 bytes

我哋用兩次獨立下載確認檔案一致，所以 `dates_main.txt` 採用實際 MD5；
`dates_main_original_stale_md5.txt` 保留原本嘅索引值作審計。其他 3,617 個
GDELT 1.0 每日檔全部對過官方 md5sums。詳見報告「數據質素」一節同
[METHODOLOGY.md](../../METHODOLOGY.md) §9。

## Gap coverage

`gap_coverage.tsv` 用 96 個 15 分鐘 chunks 做分母（一日 = 96）：

- 2022-11-10：88/96
- 2023-03-23：37/96
- 2025-06-14：72/96

`scripts/fetch_gap.py` 會重新下載 `gap_plan.tsv` 嘅 212 個檔案，寫
`gap_coverage.tsv`。如果只想試行，可以用 `--coverage` 指定臨時輸出路徑。
`fetch_gap.py` 會 skip 已經有 stats 嘅日期。

## 使用

```bash
python scripts/fetch_gdelt.py --workers 8
python scripts/fetch_gap.py --workers 8
```

完整下載約 31GB；見 [README.md](../../README.md)。`fetch_gdelt.py` 可以用
`--limit` 試行，或自訂 `--manifest` 只跑指定日期。

## 授權同私隱

- GDELT 資料：GDELT Project Terms of Use；使用／再分發要引用 GDELT Project
  同連結 https://www.gdeltproject.org/；見 [NOTICE.md](../../NOTICE.md)。
- 原創工作：CC BY-NC-SA 4.0；見 [LICENSE](../../LICENSE)。
- 呢啲 manifest 只包含日期、大小、MD5、URL；冇個人資料。
