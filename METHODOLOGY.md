# 方法、決策同限制（METHODOLOGY）

> **AI-work：** 本文件同 repo 內所有原創內容，均由 AI agent（DeepSeek Harness）喺人類（@tungsiyiuhk）指示下完成。GDELT 原始資料、新聞報導、官方新聞稿同其他第三方內容唔屬原創工作，跟隨原本版權／使用條款。詳見 [NOTICE.md](NOTICE.md)。

## 0. 研究動機（incentive）

呢個項目想回答一個具體、但唔容易直接量度嘅問題：

> **過去十年（2017–2026），香港喺全球新聞入面有幾受注目？**

「受注目」可以有很多種量度方法。本項目選擇用 **GDELT Event Database** 嘅事件紀錄，因為佢：

1. 每日更新，時間解析度高；
2. 事件係由新聞自動抽取，覆蓋全球多語媒體；
3. 公開、免費、可以由原始每日檔重現；
4. 有明確嘅欄位（事件類型、行為者、地理、語調、來源 URL）。

但 GDELT 唔係「真相機」。佢係一個有偏誤、有缺漏、有機器錯誤嘅自動抽取資料庫。呢個項目嘅目的，正正係**用一個公開、可重現嘅方式，描述數據入面見到嘅模式**，同時清楚列出方法同限制。

本項目唔係由一個既有嘅香港媒體研究題目開始；佢係一個 **data-first** 嘅實驗：用一個通用嘅全球事件資料庫，建立一個由下載、解壓、過濾、清理、分析到報告都可重現嘅十年觀察。呢個「可重現性」同「方法透明」本身就係項目嘅原創貢獻之一。

## 1. 研究問題

1. **量**：香港相關事件喺 2017–2026 年點變？2019 年係咪高點？之後回落定反彈？
2. **結構**：最常出現嘅行為者國家／地區係乜？最常見事件類型係乜？來源集中喺邊？`.hk` 網域佔幾多？
3. **對比**：同新加坡、台灣、澳門比，香港喺全球事件總數入面嘅佔比係咪特別高？

呢啲問題係**描述性**，唔係因果推論。報告唔會用事件數字去證明某個政策、抗議或社會運動嘅因果效果；「同期大事」只係時間對照。

## 2. 為何係 GDELT、為何係 2017–2026

- **GDELT 嘅優點**：每日、全球、公開、有事件類型／行為者／地理／語調／來源 URL，適合做十年趨勢同來源分析。
- **GDELT 嘅限制**：自動抽取、事件係新聞 mention、報導日期同事件日期唔同步、來源 URL 只係其中一篇報導、好多事件冇行為者國家編碼。呢啲限制會直接影響結果解讀，所以報告有專門「數據質素」一節。
- **時間窗口**：2017-01-01 至 2026-12-17（資料擷取日期為 2026-12-19）。呢個窗口涵蓋 2019 年高峰、2020 年之後回落、2023 年反彈，以及 2024–2025 年較低嘅水平。2026 年最後幾日未完整入庫，所以 2026 年數字要當部分年度睇。
- **2017–2018 基線**：用嚟做「2019 年之前」嘅比較；2019 年之後嘅年度比較要用覆蓋率調整。

## 3. 資料來源

- GDELT 1.0 Event Database：`https://data.gdeltproject.org/events/YYYYMMDD.export.CSV.zip`
- GDELT 2.0 15-minute Event Database：`https://data.gdeltproject.org/gdeltv2/YYYYMMDDHHMMSS.export.CSV.zip`
- GDELT 2.0 檔案清單：`https://data.gdeltproject.org/gdeltv2/masterfilelist.txt`
- GDELT Project Terms of Use：`https://www.gdeltproject.org/about.html#termsofuse`

GDELT 要求任何使用／再分發都要**引用 GDELT Project 同連結 https://www.gdeltproject.org/**。本 repo 嘅 README、NOTICE、CITATIONS 同報告都有列明。

## 4. 檔案格式同下載流程（ZIP → CSV → 過濾）

### 4.1 GDELT 1.0 每日檔

- 每日一個 `.export.CSV.zip`，裏面係一個 tab-separated `.export.CSV`（58 個欄位）。
- [`scripts/fetch_gdelt.py`](scripts/fetch_gdelt.py) 做以下步驟：
  1. 由 manifest 讀日期同 MD5；
  2. 用 `requests` 下載 ZIP；
  3. 驗證 MD5；
  4. 用 Python `zipfile` 解壓出 CSV；
  5. 將**解壓後嘅 CSV** 交給 [`scripts/filter2.awk`](scripts/filter2.awk) 過濾；
  6. 輸出 `daily/YYYYMMDD.tsv`（58 欄、tab-separated、冇 header）同 `stats/YYYYMMDD.tsv`。
- **唔會直接對 ZIP 做過濾**；一定要先解壓成 CSV。呢點係因為 GDELT 嘅內容係 ZIP 入面嘅 CSV，而且解壓後嘅 CSV 可以用一般文字工具檢查。
- 原始 ZIP 同 CSV 唔會 commit；`.gitignore` 已排除 `*.zip`、`data/daily/`、`data/stats/`、`data/tmp/`。Repo 保留咗一份**解壓後嘅樣本**（見 `data/sample/`）。

### 4.2 GDELT 2.0 缺口補檔

- 2025-06-15 至 2025-07-01 共 17 日，GDELT 1.0 同 2.0 都冇檔；呢 17 日係真正缺失。
- 另外 3 日（2022-11-10、2023-03-23、2025-06-14）有部分 2.0 檔案可用：
  - 2022-11-10：88/96 chunks
  - 2023-03-23：37/96 chunks
  - 2025-06-14：72/96 chunks
- [`scripts/fetch_gap.py`](scripts/fetch_gap.py) 讀 `data/manifests/gap_plan.tsv`（日期、時間、大小、MD5、URL），下載、驗證、解壓每個 15 分鐘 ZIP，再用 [`scripts/filter_g20.awk`](scripts/filter_g20.awk) 將 61 欄轉換成 58 欄，寫入 `daily/` 同 `stats/`。
- 缺口日嘅 `stats/` 同 `daily/` 會同其他日一樣被 `build_dataset.py` 同 `analyze.py` 使用；`gap_coverage.tsv` 記錄每日實際 chunk 數同覆蓋比例。

## 5. 香港相關事件定義

一條 GDELT 事件只要符合以下**任何一項**，就會入選：

1. 行動地點在香港：`ActionGeo_CountryCode = "HK"`
2. 任何一方行為者嘅地理位置在香港：`Actor1Geo_CountryCode = "HK"` 或 `Actor2Geo_CountryCode = "HK"`
3. 任何一方行為者嘅國家代碼係 HKG：`Actor1CountryCode = "HKG"` 或 `Actor2CountryCode = "HKG"`
4. 行為者或地點名稱含 `Hong Kong` 或 `Hongkong`（不分大小寫）：`Actor1Name`、`Actor2Name`、`Actor1Geo_FullName`、`Actor2Geo_FullName`、`ActionGeo_FullName`

呢個定義係**寬鬆**嘅：佢包括「喺香港發生」同「香港作為行為者」兩類事件，亦包括「名稱提到香港」嘅事件。呢個選擇係刻意嘅——想捕捉所有可能同香港有關嘅事件，但會令「香港相關事件」包含一啲只係提到香港、未必以香港為中心嘅事件。報告嘅「行動地點在香港」佔全部香港相關事件約 76.6%，可以作為一個較嚴格嘅子集。

**唔包括**：
- 只有 `SOURCEURL` 網域係 `.hk`、但事件本身唔涉及香港嘅事件（除非符合上面任何一項）。
- 只有標題／文章內容提到香港、但 GDELT 欄位冇捕捉到嘅事件（呢個係 GDELT 抽取限制，唔係我哋可以完全解決）。

## 6. 去重

- GDELT 1.0 同 2.0 嘅每日檔可能包含重複嘅 `GLOBALEVENTID`（同一事件喺唔同日期／不同檔案重覆出現）。
- `build_dataset.py` 按 `GLOBALEVENTID` 去重，保留：
  1. 最新 `report_date`（即 `DATEADDED` 所屬嘅每日檔日期）；
  2. 如果同一個 `report_date` 有多條，保留 `NumArticles` 最高嘅一條。
- 呢個「保留最新報導」嘅規則會令事件嘅 `report_date` 偏後，但 `event_date`（`SQLDATE`）唔變。分析趨勢時用 `event_date`；分析報導滯後時用 `report_date`。
- 原始過濾後事件紀錄 1,090,226 條；日期範圍內 1,085,778 條；去重後 1,085,778 條（日期範圍內重複 ID = 0）。2025 年缺口同部分覆蓋日唔計入「冇數據」事件。

## 7. Derived columns

`build_dataset.py` 保留全部 58 個 GDELT 1.0 欄位，另外加：

| 欄位 | 定義 |
|---|---|
| `file_date` | 每日檔日期（YYYYMMDD，由檔名抽出；即報導加入 GDELT 嘅日期） |
| `report_date` | `file_date` 轉成日期 |
| `event_date` | `SQLDATE` 轉成日期 |
| `source_domain` | `SOURCEURL` 嘅 hostname，轉小寫，去除 `www.` |
| `action_geo_hk` | `ActionGeo_CountryCode = 'HK'` |
| `actor_geo_hk` | `Actor1Geo_CountryCode = 'HK'` 或 `Actor2Geo_CountryCode = 'HK'` |
| `actor_country_hk` | `Actor1CountryCode = 'HKG'` 或 `Actor2CountryCode = 'HKG'` |
| `name_hk` | 行為者／地點名稱含 `hong kong` 或 `hongkong` |
| `tone` | `AvgTone` 轉 double |
| `goldstein` | `GoldsteinScale` 轉 double |
| `n_mentions` | `NumMentions` 轉 bigint |
| `n_sources` | `NumSources` 轉 bigint |
| `n_articles` | `NumArticles` 轉 bigint |
| `quad` | `QuadClass` 轉 int（1=言語合作、2=實質合作、3=言語衝突、4=實質衝突） |
| `is_root` | `IsRootEvent` 轉 int |
| `hk_related` | `action_geo_hk OR actor_geo_hk OR actor_country_hk OR name_hk` |

完整欄位字典見 [DATA_DICTIONARY.md](DATA_DICTIONARY.md)。

## 8. 分析指標

- **事件數**：GDELT 事件紀錄數，唔係文章數。同一單新聞可以抽成多條事件。
- **文章數**：`NumArticles` 總和，係 GDELT 對事件嘅報導強度聚合，唔係我哋逐篇爬出嚟嘅。
- **行為者國家**：每個事件可以有 Actor1 同 Actor2 兩個國家；「涉及某國嘅事件」可以加埋多過總事件數。好多事件冇國家編碼，所以 actor 分析只覆蓋有編碼嘅事件。
- **事件類型**：CAMEO `EventRootCode`（01–20）。
- **語調**：GDELT `AvgTone`，負數偏負面；係 GDELT 對報導用字嘅情緒估計，唔係香港人嘅意見，也唔係事件本身嘅好壞。
- **來源網域**：`SOURCEURL` 嘅 hostname，只係每條事件嘅其中一篇報導。
- **Attention ratio**：每月 `ActionGeo_CountryCode = HK` 事件數 ÷ 該月全球事件總數 × 1,000；用 12 個月移動平均畫圖。呢個係「事件庫入面嘅佔比」，唔係人口加權後嘅人均曝光。
- **Coverage**：每日有數據（1）、部分覆蓋（chunks/96）或全缺（0）；`full_equivalent_days` 係每日 coverage fraction 總和。月度／年度每日平均用 coverage 調整。

## 9. 覆蓋同質素

- 分析期間 3,638 日；有數據 3,621 日（99.5%）；全缺 17 日；部分覆蓋 3 日；全職等值 3,620.1 日。
- 17 日全缺：2025-06-15 至 2025-07-01（GDELT 1.0/2.0 都冇檔）。
- 3 日部分覆蓋：2022-11-10（88/96）、2023-03-23（37/96）、2025-06-14（72/96）。
- MD5：3,617 個 GDELT 1.0 每日檔對過官方 md5sums，全部通過；2023-03-22 官方 md5sums 同實際檔案唔符（實際 MD5 `a246cae99ab87a045c231a61808b25fb`，大小 4,223,243 bytes），用兩次獨立下載確認後採用；3 日 GDELT 2.0 補檔亦對過 masterfilelist MD5。
- 欄位長度異常：0 條；最終下載失敗：0 個（中途 2 個 transient 失敗已重試）。
- 來源網域 14,423 個；行為者國家 212 個；平均語調 -2.36。
- 主要欄位完整度：`SOURCEURL` 100%、`EventRootCode` 100%、`AvgTone` 100%、`ActionGeo_CountryCode` 99.3%、`ActionGeo_FullName` 99.3%、`Actor1CountryCode` 44.9%、`Actor2CountryCode` 35.9%、`NumArticles` 100%。

## 10. 主要發現（同報告一致）

- 2019 年係十年高峰：251,997 宗；2019-08 每 1,000 宗全球事件有 8.06 宗行動地點在香港；最高單日 2019-08-13（3,102 宗）。
- 2020 年後回落，2023 年反彈：每日平均 2019 年 690 → 2020 年 481 → 2021 年 267 → 2022 年 186 → 2023 年 226 → 2024 年 200 → 2025 年 167（2019 年嘅 24%）。
- 最常出現行為者國家：中國（312,647 宗涉及）；最常見事件類型：磋商（266,997 宗）；最常見來源網域：scmp.com（58,502 宗）；`.hk` 網域佔 4.0%。
- 同新加坡、台灣、澳門比較：香港嘅 attention ratio 喺 2019 年見頂，之後回落；台灣喺 2023–2024 年反而升至約 5 宗／千宗。

## 11. 重要限制（唔可以忽略）

1. GDELT 係自動事件抽取；會有分類、地理編碼、行為者編碼錯誤。
2. 「事件」係新聞 mention，唔係實際事件數；同一單新聞可以抽成多條事件。
3. `SOURCEURL` 只係每條事件嘅其中一篇報導，唔代表全部媒體。
4. 好多事件冇 Actor1／Actor2 國家編碼（Actor1 44.9%、Actor2 35.9% 有值）；actor 分析只覆蓋有編碼嘅事件。
5. 2025-06-15 至 2025-07-01 共 17 日完全缺失；2022-11-10、2023-03-23、2025-06-14 只有部分時段。
6. 2026 年數據截至 12 月 17 日；最近事件可能未完整入庫。
7. `NumArticles` 係 GDELT 聚合，唔係我哋逐篇爬出嚟嘅文章數。
8. 來源網域分佈反映 GDELT 嘅來源選擇同抽取，唔代表全香港媒體嘅市場佔有率。
9. 語調係 GDELT 對報導用字嘅情緒估計，唔係民意調查。
10. 呢份報告只作描述性分析，唔會就個別事件嘅成因下結論；「同期大事」只作時間對照。

## 12. 復現步驟

### 12.1 由已 commit 嘅資料重跑分析

```bash
pip install -r requirements.txt
python scripts/analyze.py \
  --events data/hk_gdelt_events.parquet \
  --stats-csv data/daily_stats.csv \
  --gap-coverage data/manifests/gap_coverage.tsv \
  --out analysis
python scripts/build_report.py --analysis data --out report
```

`data/` 已經係完整分析輸出（包括 `quality.json`）；`build_report.py --analysis data` 可以直接生成報告。`analyze.py` 嘅 `--stats-csv` 係俾你由已 commit 嘅 `daily_stats.csv` 重算聚合，唔需要 3,621 個 stats 檔案。

### 12.2 由零開始重建

```bash
python scripts/fetch_gdelt.py --workers 8
python scripts/fetch_gap.py --workers 8
python scripts/build_dataset.py --daily data/daily --stats data/stats --out data
python scripts/analyze.py --events data/hk_gdelt_events.parquet --stats-dir data/stats \
  --gap-coverage data/manifests/gap_coverage.tsv --out data
python scripts/build_report.py --analysis data --out report
```

完整下載約 31GB（原始 GDELT ZIP），需時取決於網絡；`fetch_gdelt.py` 可以用 `--limit` 試行，或自訂 `--manifest` 只跑指定日期。`fetch_gap.py` 會重寫 `data/manifests/gap_coverage.tsv`；若只想試行，可以用 `--coverage` 指定臨時輸出路徑。

### 12.3 只睇報告

```bash
python -m http.server 8000
# 打開 http://127.0.0.1:8000/report/index.html
```

報告用 CDN 載入 Plotly 4.1.1，所以要連網；如果想要完全離線，可以自行下載 `plotly-4.1.1.min.js` 放喺 `report/` 並改 `report/template.html` 嘅 script 標籤。

## 13. 決策記錄（點解咁做）

- **為何用 GDELT 1.0 做主要來源？** 每日檔係 58 欄、覆蓋完整日、易對 MD5；2.0 嘅 15 分鐘檔用嚟補 1.0 缺失日。
- **為何用 `SQLDATE` 做事件日期？** `SQLDATE` 係事件發生日期；`DATEADDED` 係加入 GDELT 日期，會受報導／入庫延遲影響。
- **為何要去重？** 同一 GLOBALEVENTID 可以喺唔同日期重覆出現；唔去重會令事件數膨脹。
- **為何保留最新 `report_date`？** 同一事件後續報導通常有更完整嘅文章數；保留最新報導可以減少重覆計數。
- **為何 2023 年反彈？** 數據顯示 2023 年事件數同佔比回升；報告只描述，唔會斷言原因。
- **為何 2019 年係高峰？** 2019 年 6 月開始上升，8 月見頂；同當時社會運動時間重疊。報告只做時間對照，唔會推斷因果。
- **為何 `.hk` 網域咁低？** GDELT 嘅來源選擇受英文報導、國際通訊社、機器可讀網站、來源清單等因素影響；呢個數字唔應該解讀成「香港媒體唔報導香港」。
- **為何 actor 國家總數加埋會多過事件數？** 一個事件可以同時有 Actor1 同 Actor2 兩個國家；「涉及某國」係 union，唔係互斥分類。
- **為何 Wikipedia／其他第三方内容唔喺呢個 repo？** 呢個 repo 只圍繞 GDELT 事件分析；第三方內容跟隨原版權，唔會喺呢度再分發。

## 14. 原創工作、授權、引用

- **原創工作**（選擇、過濾規則、清洗、derived columns、分析、圖表、報告文字、程式碼、文件）：**CC BY-NC-SA 4.0**；見 [LICENSE](LICENSE)。
- **GDELT 資料**：跟隨 GDELT Project Terms of Use（使用／再分發要引用 GDELT Project 同連結 https://www.gdeltproject.org/）；見 [NOTICE.md](NOTICE.md)。
- **新聞報導／外部來源**：跟隨各出版商／機構版權；本 repo 冇轉載全文，只保留 metadata／URL／短事實摘要；見 [CITATIONS.md](CITATIONS.md)。
- **AI-work**：原創工作由 AI agent 喺人類指示下完成；見 [README.md](README.md) 同 [NOTICE.md](NOTICE.md)。

## 15. 資料倫理同私隱

- 本 repo 只使用公開 GDELT 事件資料同公開來源 URL；冇包含任何個人私下資料。
- 新聞文章全文冇被複製；所有 `SOURCEURL` 都係指向原報導嘅公開連結。
- 如你係權利人，認為某段短摘錄／某個連結需要處理，請開 GitHub issue；會按原版權要求處理。

## 16. 聯絡

- GitHub Issues：https://github.com/tungsiyiuhk/hk-gdelt-2026/issues
- 請用 issue 討論數據、方法、復現或權利問題；唔好喺 public issue 貼個人資料。
