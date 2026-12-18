# 樣本資料（unzipped CSV）

呢個資料夾用嚟展示 GDELT 每日檔由 **ZIP → CSV → 過濾** 嘅流程，方便讀者
直接睇到原始 CSV 同過濾後嘅 TSV 係乜樣。呢度嘅檔案係**已解壓**嘅文字檔，
唔係 `.zip`。

| 檔案 | 內容 |
|---|---|
| `20190813.export.CSV.head` | 2019-08-13 GDELT 1.0 原始 CSV 嘅頭 500 行（解壓後） |
| `20190813.hk.tsv` | 同一天經 `filter2.awk` 過濾後嘅完整香港事件（58 欄、tab-separated、冇 header） |
| `20190813.stats.tsv` | 同一天嘅 stats 行 |

## 重要說明

- `20190813.export.CSV.head` 只係**頭 500 行**，唔係完整一日。完整原始 CSV 約
  58MB；原始 ZIP 約 10.4MB。完整原始檔可由
  [`scripts/fetch_gdelt.py`](../../scripts/fetch_gdelt.py) 重新下載。
- GDELT 每日檔裏面嘅事件可以有唔同 `SQLDATE`（事件發生日期）；檔名日期係
  `file_date`（報導加入 GDELT 嘅日期）。所以 2019-08-13 嘅檔案入面，會有
  其他日期嘅事件；而 2019-08-13 嘅事件亦可能喺其他日期嘅檔案出現。
- 因此：`20190813.stats.tsv` 嘅 `hk_rows = 3,092` 係「2019-08-13 檔案入面
  符合香港定義嘅行數」；報告講嘅「2019-08-13 有 3,102 宗事件」係按
  `event_date = 2019-08-13` 計，兩個數字嘅定義唔同。呢個差異正好展示
  「檔案日期」同「事件日期」要分開。
- `20190813.hk.tsv` 係**完整**過濾後嘅一日（3,092 行），唔係 head。

## 點樣自己試

```bash
# 下載 2019-08-13 一日，解壓 CSV，保留 CSV，過濾
printf '20190813\t10448783\t56d6556cc9fed08f955ebb9488375387\n' > /tmp/one.tsv
python scripts/fetch_gdelt.py --manifest /tmp/one.tsv \
  --daily-dir /tmp/out/daily --stats-dir /tmp/out/stats \
  --tmp-dir /tmp/out/tmp --keep-csv --limit 1
```

完整下載／重建步驟見 [README.md](../../README.md) 同
[METHODOLOGY.md](../../METHODOLOGY.md)。

## 版權

- GDELT 資料：GDELT Project Terms of Use；使用／再分發要引用 GDELT Project
  同連結 https://www.gdeltproject.org/；見 [NOTICE.md](../../NOTICE.md)。
- 原創工作：CC BY-NC-SA 4.0；見 [LICENSE](../../LICENSE)。
- 本樣本只包含 GDELT 事件 metadata 同 `SOURCEURL`，冇新聞全文。
