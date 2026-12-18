# 欄位字典（DATA DICTIONARY）

> **AI-work：** 本文件由 AI agent（DeepSeek Harness）喺人類（@tungsiyiuhk）指示下完成。GDELT 欄位嘅定義跟隨 GDELT 官方文件；見 [CITATIONS.md](CITATIONS.md)。GDELT 資料跟隨 GDELT Terms of Use；見 [NOTICE.md](NOTICE.md)。

## 1. 最終資料集

`data/hk_gdelt_events.parquet`

- 1,085,778 條事件（2017-01-01 至 2026-12-17，`event_date` 範圍）。
- 58 個 GDELT 1.0 欄位 + 16 個 derived columns（見 §3）。
- 已按 `GLOBALEVENTID` 去重，保留最新 `report_date`、其次最高 `NumArticles`。
- 只包含符合香港相關定義嘅事件（見 [METHODOLOGY.md](METHODOLOGY.md) §5）。
- 由 `scripts/build_dataset.py` 產生；壓縮方式 ZSTD。

## 2. GDELT 1.0 欄位（58 個）

| # | 欄位 | 意思 |
|---:|---|---|
| 1 | `GLOBALEVENTID` | 事件唯一 ID |
| 2 | `SQLDATE` | 事件日期（YYYYMMDD） |
| 3 | `MonthYear` | 事件年月（YYYYMM） |
| 4 | `Year` | 事件年份 |
| 5 | `FractionDate` | 事件日期嘅年分數 |
| 6 | `Actor1Code` | Actor 1 嘅 CAMEO 代碼 |
| 7 | `Actor1Name` | Actor 1 名稱 |
| 8 | `Actor1CountryCode` | Actor 1 國家代碼（香港 = HKG） |
| 9 | `Actor1KnownGroupCode` | Actor 1 已知群體代碼 |
| 10 | `Actor1EthnicCode` | Actor 1 族裔代碼 |
| 11 | `Actor1Religion1Code` | Actor 1 宗教代碼 1 |
| 12 | `Actor1Religion2Code` | Actor 1 宗教代碼 2 |
| 13 | `Actor1Type1Code` | Actor 1 類型代碼 1 |
| 14 | `Actor1Type2Code` | Actor 1 類型代碼 2 |
| 15 | `Actor1Type3Code` | Actor 1 類型代碼 3 |
| 16 | `Actor2Code` | Actor 2 嘅 CAMEO 代碼 |
| 17 | `Actor2Name` | Actor 2 名稱 |
| 18 | `Actor2CountryCode` | Actor 2 國家代碼（香港 = HKG） |
| 19 | `Actor2KnownGroupCode` | Actor 2 已知群體代碼 |
| 20 | `Actor2EthnicCode` | Actor 2 族裔代碼 |
| 21 | `Actor2Religion1Code` | Actor 2 宗教代碼 1 |
| 22 | `Actor2Religion2Code` | Actor 2 宗教代碼 2 |
| 23 | `Actor2Type1Code` | Actor 2 類型代碼 1 |
| 24 | `Actor2Type2Code` | Actor 2 類型代碼 2 |
| 25 | `Actor2Type3Code` | Actor 2 類型代碼 3 |
| 26 | `IsRootEvent` | 係咪 root event（1/0） |
| 27 | `EventCode` | CAMEO 完整事件代碼 |
| 28 | `EventBaseCode` | CAMEO 事件基礎代碼 |
| 29 | `EventRootCode` | CAMEO 事件根代碼（01–20） |
| 30 | `QuadClass` | 1=言語合作、2=實質合作、3=言語衝突、4=實質衝突 |
| 31 | `GoldsteinScale` | Goldstein 衝突／合作分數 |
| 32 | `NumMentions` | 事件被提及次數 |
| 33 | `NumSources` | 事件來源數 |
| 34 | `NumArticles` | 相關文章數（GDELT 聚合） |
| 35 | `AvgTone` | 平均語調（負數偏負面） |
| 36 | `Actor1Geo_Type` | Actor 1 地理類型 |
| 37 | `Actor1Geo_FullName` | Actor 1 地點全名 |
| 38 | `Actor1Geo_CountryCode` | Actor 1 地點國家（香港 = HK） |
| 39 | `Actor1Geo_ADM1Code` | Actor 1 一級行政區代碼 |
| 40 | `Actor1Geo_Lat` | Actor 1 緯度 |
| 41 | `Actor1Geo_Long` | Actor 1 經度 |
| 42 | `Actor1Geo_FeatureID` | Actor 1 地理特徵 ID |
| 43 | `Actor2Geo_Type` | Actor 2 地理類型 |
| 44 | `Actor2Geo_FullName` | Actor 2 地點全名 |
| 45 | `Actor2Geo_CountryCode` | Actor 2 地點國家（香港 = HK） |
| 46 | `Actor2Geo_ADM1Code` | Actor 2 一級行政區代碼 |
| 47 | `Actor2Geo_Lat` | Actor 2 緯度 |
| 48 | `Actor2Geo_Long` | Actor 2 經度 |
| 49 | `Actor2Geo_FeatureID` | Actor 2 地理特徵 ID |
| 50 | `ActionGeo_Type` | 行動地點類型 |
| 51 | `ActionGeo_FullName` | 行動地點全名 |
| 52 | `ActionGeo_CountryCode` | 行動地點國家（香港 = HK） |
| 53 | `ActionGeo_ADM1Code` | 行動地點一級行政區代碼 |
| 54 | `ActionGeo_Lat` | 行動地點緯度 |
| 55 | `ActionGeo_Long` | 行動地點經度 |
| 56 | `ActionGeo_FeatureID` | 行動地點地理特徵 ID |
| 57 | `DATEADDED` | 加入 GDELT 資料庫日期（YYYYMMDDHHMMSS） |
| 58 | `SOURCEURL` | 其中一篇來源報導 URL |

### 2.1 GDELT 2.0 15 分鐘檔（補缺口用）

GDELT 2.0 係 61 欄，包含 GDELT 1.0 嘅資料加 ADM2（第二級行政區）等同機械讀取欄位。本項目用 [`scripts/filter_g20.awk`](scripts/filter_g20.awk) 將 61 欄轉換成 58 欄 schema：

- 保留事件、行為者、地點、語調、文章數、`DATEADDED`、`SOURCEURL` 等分析需要嘅欄位；
- 丟棄 ADM2 等唔用嘅欄位；
- 加返 `file_date`（由 15 分鐘檔日期組成）；
- 輸出格式同 GDELT 1.0 過濾後嘅 58 欄一致。

所以 `daily/` 入面不論係 1.0 定 2.0 補檔，都係同一個 58 欄 schema。呢個轉換嘅完整欄位順序以 `filter_g20.awk` 為準。

## 3. Derived columns（16 個）

| 欄位 | 類型 | 定義 |
|---|---|---|
| `file_date` | string | 每日檔日期（YYYYMMDD）；即報導加入 GDELT 嘅日期 |
| `report_date` | date | `file_date` 轉日期 |
| `event_date` | date | `SQLDATE` 轉日期 |
| `source_domain` | string | `SOURCEURL` 嘅 hostname，小寫，去 `www.` |
| `action_geo_hk` | boolean | `ActionGeo_CountryCode = 'HK'` |
| `actor_geo_hk` | boolean | `Actor1Geo_CountryCode = 'HK'` 或 `Actor2Geo_CountryCode = 'HK'` |
| `actor_country_hk` | boolean | `Actor1CountryCode = 'HKG'` 或 `Actor2CountryCode = 'HKG'` |
| `name_hk` | boolean | 行為者／地點名稱含 `hong kong` 或 `hongkong` |
| `hk_related` | boolean | 上面四個 boolean 嘅 OR（香港相關定義） |
| `tone` | double | `AvgTone` |
| `goldstein` | double | `GoldsteinScale` |
| `n_mentions` | bigint | `NumMentions` |
| `n_sources` | bigint | `NumSources` |
| `n_articles` | bigint | `NumArticles` |
| `quad` | integer | `QuadClass` |
| `is_root` | integer | `IsRootEvent` |

（`build_dataset.py` 總共加咗 16 個 derived columns；`file_date` 係其中一個。完整以 `data/hk_gdelt_events.parquet` schema 為準。）

## 4. 過濾後每日檔（`data/daily/YYYYMMDD.tsv`）

- 58 欄、tab-separated、**冇 header**；每行一個事件。
- 只包含符合香港相關定義嘅事件。
- `file_date` 由檔名表示；唔喺 58 欄入面。
- 由 `fetch_gdelt.py` / `fetch_gap.py` 用 `filter2.awk` / `filter_g20.awk` 產生。
- 因為 `daily/` 好大，**唔會 commit**；`data/sample/20190813.hk.tsv` 係其中一日嘅樣本。

## 5. 每日 stats（`data/daily_stats.csv` / `data/stats/YYYYMMDD.tsv`）

| 欄位 | 意思 |
|---|---|
| `file_date` | 每日檔日期（YYYYMMDD） |
| `total_rows` | 該檔總行數（GDELT 事件紀錄） |
| `hk_rows` | 該檔符合香港相關定義嘅行數 |
| `bad_rows` | 欄位數目異常嘅行數 |
| `day_total` | 該檔 `SQLDATE = file_date` 嘅事件數 |
| `day_HK` | 該檔 `SQLDATE = file_date` 且 `ActionGeo_CountryCode = HK` 嘅事件數 |
| `day_SN` | 同上，新加坡 |
| `day_TW` | 同上，台灣 |
| `day_MC` | 同上，澳門 |
| `day_CH` | 同上，中國 |
| `day_US` | 同上，美國 |
| `day_UK` | 同上，英國 |
| `zip_bytes` | 該 GDELT ZIP 檔案大小（bytes） |
| `md5ok` | 1=MD5 驗證通過 |

`data/daily_stats.csv` 係 3,621 日嘅合併版（3,618 個 1.0 檔 + 3 個 2.0 補檔日）；`data/stats/` 係逐日 TSV（唔 commit）。

## 6. 其他資料檔案

| 檔案 | 內容 |
|---|---|
| `data/summary.json` | 報告用嘅摘要數字：事件數、日期範圍、tone、top sources／actors／codes、coverage、gap coverage 等 |
| `data/quality.json` | `build_dataset.py` 產生嘅質素指標：raw rows、unique IDs、flag counts、completeness、lag percentiles、source domains 等 |
| `data/daily_calendar.csv` | 逐日 coverage：`has_data`、`partial`、`coverage_fraction`、每日 stats |
| `data/gap_coverage.csv` | 3 個 gap 日嘅 chunk 數、覆蓋比例、zip bytes、first/last time |
| `data/monthly_events.csv` | 每月事件數、action HK 事件數、平均 tone、文章數 |
| `data/quad_monthly.csv` | 每月 QuadClass 事件數 |
| `data/yearly_events.csv` | 每年事件數、action HK、平均 tone、衝突佔比、文章數 |
| `data/event_codes.csv` | CAMEO root code 事件數、平均 tone |
| `data/actor_countries.csv` | 行為者國家事件數（union） |
| `data/actor_countries_yearly.csv` | 行為者國家 × 年份 |
| `data/actor_pairs.csv` | Actor1 → Actor2 國家配對 |
| `data/actor_names.csv` | 最常見行為者名稱（top 200） |
| `data/source_domains.csv` | 來源網域事件數、平均 tone |
| `data/source_hk_share_yearly.csv` | 每年 `.hk` 網域事件佔比 |
| `data/source_top10_share_yearly.csv` | 每年 Top 10 網域事件佔比 |
| `data/top10_source_domains.csv` | Top 10 來源網域 |
| `data/attention_monthly.csv` | 每月 HK／SN／TW／MC 事件佔比（per 1,000） |
| `data/hk_locations.csv` | 香港具體地點事件數 |
| `data/lag_distribution.csv` | 事件日期同報導日期滯後分佈 |
| `data/top_days_by_events.csv` | 單日事件數最高嘅日子 |
| `data/top_days_by_articles.csv` | 單日文章數最高嘅日子 |
| `data/top_days_top_codes.csv` | 最高事件量日子嘅主要事件類型 |
| `data/top_days_top_actors.csv` | 最高事件量日子嘅主要行為者 |
| `data/yearly_top_codes.csv` | 每年主要事件類型 |
| `data/yearly_top_actors.csv` | 每年主要行為者 |

## 7. Manifests（`data/manifests/`）

| 檔案 | 內容 |
|---|---|
| `dates_main.txt` | 3,618 個 GDELT 1.0 每日檔：`date<TAB>zip_size<TAB>md5`；2023-03-22 已更正為實際 MD5 |
| `dates_main_original_stale_md5.txt` | 官方索引原本嘅 2023-03-22 stale MD5（留作審計） |
| `gap_plan.tsv` | 3 個 gap 日、212 個 GDELT 2.0 15 分鐘檔：`date<TAB>time<TAB>size<TAB>md5<TAB>url` |
| `gap_coverage.tsv` | 3 個 gap 日實際 chunks / expected chunks / zip bytes / status / first／last time |
| `missing_dates.txt` | 20 個 GDELT 1.0 完全冇檔嘅日期（其中 17 日係 2025-06-15..07-01；另外 3 日有 2.0 補檔） |
| `README.md` | 呢啲 manifest 嘅版本、MD5 例外同使用方法 |

## 8. 樣本（`data/sample/`）

| 檔案 | 內容 |
|---|---|
| `20190813.export.CSV.head` | 2019-08-13 GDELT 1.0 原始 CSV 嘅頭 500 行（解壓後，唔係 ZIP） |
| `20190813.hk.tsv` | 同一天經 `filter2.awk` 過濾後嘅完整香港事件（58 欄、冇 header） |
| `20190813.stats.tsv` | 同一天嘅 stats 行 |
| `README.md` | 樣本說明 |

呢個樣本展示 **ZIP → CSV → 過濾** 嘅流程：先解壓，再對 CSV 跑 filter。原始 ZIP 同完整 58MB CSV 唔會 commit；`fetch_gdelt.py` 可以重新下載。

## 9. 資料限制

- 事件數 ≠ 文章數；同一單新聞可以抽成多條事件。
- `NumArticles` 係 GDELT 聚合，唔係我哋逐篇爬出嚟嘅。
- `SOURCEURL` 只係每條事件嘅其中一篇報導。
- Actor 國家編碼好多係空白；actor 分析只覆蓋有編碼嘅事件。
- 17 日全缺、3 日部分覆蓋；月度／年度比較要用 coverage 調整。
- GDELT 嘅 CAMEO 分類、地理編碼、語調都係自動估計，會有錯誤。
- 呢個資料集只包含符合香港相關定義嘅事件；唔係全量 GDELT。

完整方法／限制見 [METHODOLOGY.md](METHODOLOGY.md)；報告嘅「數據質素」一節有更多視覺化。
