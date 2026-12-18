# 香港喺全球新聞入面（2017–2026）— GDELT 十年事件分析

> **AI-work 聲明：本倉庫嘅原創工作（資料處理、分析、程式碼、報告、圖表、文件）由 AI agent（DeepSeek Harness）喺人類指示下完成。** 人類提供研究問題、方向同審閱；AI 負責資料工程、分析、寫作同圖表。GDELT 原始資料、新聞來源同其他第三方內容**唔屬原創工作**，跟隨原本版權／使用條款。詳見 [NOTICE.md](NOTICE.md)。

呢個項目用公開嘅 [GDELT Project](https://www.gdeltproject.org/) 事件資料庫，整理 2017-01-01 至 2026-12-17 年香港相關事件，回答一個具體問題：

> **過去十年，香港喺全球新聞入面有幾受注目？**

⚠️ 本倉庫係**非商業學術分析**。原創工作以 **CC BY-NC-SA 4.0** 授權；GDELT 資料跟隨 GDELT 嘅 Terms of Use；新聞報導同其他第三方內容跟隨原版權。報告冇轉載新聞全文，只使用 GDELT 事件 metadata、`SOURCEURL` 連結，同少量已註明出處嘅事實摘要。

![報告預覽](report/assets/preview.png)

## 快速連結

| 想睇乜 | 去邊 |
|---|---|
| 互動報告（GitHub Pages；直接打開） | https://tungsiyiuhk.github.io/hk-gdelt-2026/ |
| 互動報告（repo 內 HTML，Plotly；瀏覽器打開） | [`report/index.html`](report/index.html) |
| 最終事件資料集（Parquet，1,085,778 條） | [`data/hk_gdelt_events.parquet`](data/hk_gdelt_events.parquet) |
| 研究動機、完整方法、決策同限制 | [`METHODOLOGY.md`](METHODOLOGY.md) |
| 欄位字典（58 個 GDELT 欄位 + derived columns） | [`DATA_DICTIONARY.md`](DATA_DICTIONARY.md) |
| 引用來源同 URL | [`CITATIONS.md`](CITATIONS.md) |
| 第三方內容／權利聲明 | [`NOTICE.md`](NOTICE.md) |
| 原始授權條文 | [`LICENSE`](LICENSE) |
| 原始 GDELT 每日檔清單同 MD5 manifest | [`data/manifests/`](data/manifests/) |
| 壓縮檔解開後嘅原始 CSV 樣本 | [`data/sample/`](data/sample/) |

## 研究問題同 incentive

呢個項目唔係由一個現成嘅「香港媒體研究」題目開始，而係一個 **data-first** 嘅實驗：如果用一個每日更新、由新聞自動抽取事件嘅公開資料庫，可否建立一個由頭到尾可重現嘅十年觀察？

研究問題分三層：

1. **量**：香港相關事件喺 2017–2026 年點變？2019 年係咪一個高點？之後有冇回落／反彈？
2. **結構**：邊啲行為者／國家最常出現？最常見嘅事件類型係乜？消息來源集中喺邊？`.hk` 網域佔幾多？
3. **對比**：同新加坡、台灣、澳門比，香港喺全球事件庫入面嘅佔比係咪特別高？

呢個項目**只作描述性分析**：唔會用事件數字去證明個別政策或社會運動嘅因果。報告嘅「同期大事」只係時間對照，並已註明出處。

完整研究設計、為何揀 GDELT、點解係 2017–2026、點處理 2019 年高峰、點解事件數唔等於文章數、以及所有技術決策，見 [METHODOLOGY.md](METHODOLOGY.md)。

## 主要發現（摘要）

| 發現 | 數字 |
|---|---:|
| 十年高峰年份 | **2019 年：251,997 宗**香港相關事件 |
| 最高單月全球佔比 | **2019-08：每 1,000 宗全球事件有 8.06 宗**行動地點在香港 |
| 最高單日 | **2019-08-13：3,102 宗**香港相關事件 |
| 2025 年每日平均 | **約 167 宗**，係 2019 年嘅 **24%** |
| 最常出現行為者國家／地區 | **中國**（312,647 宗事件涉及） |
| 最常見事件類型 | **磋商**（266,997 宗） |
| 最常見來源網域 | **scmp.com**（58,502 宗） |
| `.hk` 網域佔比 | **4.0%**（以事件數計） |

更完整嘅圖表、方法、限制同數據質素數字，請睇 [`report/index.html`](report/index.html)。

## 數據覆蓋

| 項目 | 數字 |
|---|---:|
| 分析期間 | 2017-01-01 至 2026-12-17 |
| 日曆日數 | 3,638 |
| 有數據日數 | 3,621（99.5%） |
| 全缺日數 | 17（2025-06-15 至 2025-07-01） |
| 部分覆蓋日 | 3（2022-11-10 88/96、2023-03-23 37/96、2025-06-14 72/96） |
| 全職等值日數 | 3,620.1 |
| 每日事件檔 | 3,618 個 GDELT 1.0 檔 + 3 個 GDELT 2.0 補檔日 |
| 原始事件紀錄（過濾後） | 1,090,226 |
| 日期範圍內事件（去重後） | 1,085,778 |
| 來源網域 | 14,423 |
| 行為者國家 | 212 |

GDELT 1.0 同 2.0 喺 2025-06-15 至 2025-07-01 都冇事件檔，所以呢 17 日係真正缺失，唔係我哋漏下載。另外 3 日只有部分時段，已在報告同 `daily_calendar.csv` 逐日標示。詳細覆蓋率見報告嘅「數據質素」一節。

## 為何原始 ZIP 唔喺 repo？

GDELT 1.0 嘅 3,618 個每日檔，壓縮檔合計約 **31GB**；解壓後更大。GitHub 唔適合存放呢個容量，而且 GDELT 官方檔案可以直接由公開伺服器下載，冇必要複製一份。

所以：

- 原始 `.zip` 同解壓後嘅 `daily/*.tsv`、`stats/*.tsv` **唔會 commit**；`.gitignore` 已排除 `*.zip`、`data/daily/`、`data/stats/`、`data/tmp/`。
- [`scripts/fetch_gdelt.py`](scripts/fetch_gdelt.py) 會由 GDELT 下載 ZIP，**用 Python `zipfile` 解壓成 CSV**，再跑 [`filter2.awk`](scripts/filter2.awk)；[`scripts/fetch_gap.py`](scripts/fetch_gap.py) 會由 GDELT 2.0 15 分鐘檔補缺口。
- Repo 入面保留咗**解壓後嘅樣本**：[`data/sample/20190813.export.CSV.head`](data/sample/20190813.export.CSV.head)（2019-08-13 原始 CSV 嘅頭 500 行）同 [`data/sample/20190813.hk.tsv`](data/sample/20190813.hk.tsv)（同一日經 `filter2.awk` 過濾後嘅完整香港子集）。呢啲係 `.CSV`／`.tsv`，唔係 `.zip`。
- 最終清洗資料集 [`data/hk_gdelt_events.parquet`](data/hk_gdelt_events.parquet) 已 commit，包含全部 1,085,778 條日期範圍內事件。

## 重現

### 快速睇／改報告

```bash
pip install -r requirements.txt
python scripts/build_report.py --analysis data --out report
```

`data/` 已經係完整分析輸出（`summary.json`、`quality.json`、所有 CSV）。`report/template.html` 用 CDN 載入 Plotly 4.1.1，所以報告唔需要本地 JS library。

### GitHub Pages

互動報告已經部署到 GitHub Pages：https://tungsiyiuhk.github.io/hk-gdelt-2026/ 。

- Repo 內嘅 `docs` 係一個 relative symlink，指向 `report/`：`docs -> report`。
- GitHub Pages 嘅 branch 部署唔支援 symlink（官方文件要求改用 GitHub Actions），所以 `.github/workflows/pages.yml` 會將 `report/` 複製成 static artifact 再部署。網站根目錄同 `/docs/` 都會顯示同一份報告。
- Push 改動到 `report/` 或者手動觸發 workflow，就會重新部署。

### 由已 commit 嘅資料重跑分析

```bash
python scripts/analyze.py \
  --events data/hk_gdelt_events.parquet \
  --stats-csv data/daily_stats.csv \
  --gap-coverage data/manifests/gap_coverage.tsv \
  --out analysis
```

（`quality.json` 係 `build_dataset.py` 產生嘅；如果想 generate 完整報告，用上面 `--analysis data` 已包含。）

### 由零開始重建全部

```bash
# 1) 下載 GDELT 1.0 每日 ZIP，解壓 CSV，過濾香港事件
python scripts/fetch_gdelt.py --workers 8

# 2) 用 GDELT 2.0 15 分鐘檔補 3 日缺口
python scripts/fetch_gap.py --workers 8

# 3) 合併、去重、加 derived columns → Parquet + quality.json
python scripts/build_dataset.py --daily data/daily --stats data/stats --out data

# 4) 產生 monthly/yearly/actor/source/attention 等聚合
python scripts/analyze.py \
  --events data/hk_gdelt_events.parquet \
  --stats-dir data/stats \
  --gap-coverage data/manifests/gap_coverage.tsv \
  --out data

# 5) 產生報告
python scripts/build_report.py --analysis data --out report
```

⚠️ 完整下載會由 GDELT 下載約 31GB；請確保有足夠頻寬同儲存空間。`fetch_gdelt.py` 可以 `--limit` 試行，或者用 `--manifest` 只跑指定日期。

## 倉庫內容

```
.
├── README.md                 # 呢一頁
├── METHODOLOGY.md            # 研究動機、方法、決策、限制、復現
├── DATA_DICTIONARY.md        # GDELT 欄位 + derived columns
├── CITATIONS.md              # GDELT、官方來源、第三方連結
├── NOTICE.md                 # 第三方版權、GDELT Terms、學術用途聲明
├── LICENSE                   # CC BY-NC-SA 4.0（原創工作）
├── requirements.txt          # Python 套件（唔係 Python 環境）
├── .github/workflows/pages.yml # GitHub Pages（Actions）部署
├── docs -> report            # 報告軟鏈接（docs 指向 report/）
├── data/                     # 最終資料集 + 分析輸出 + manifests/sample
├── report/                   # 互動報告、CSS、模板、預覽圖（Plotly 由 CDN 載入）
└── scripts/                  # fetch / filter / build / analyze / report
```

## 授權同第三方內容

| 內容 | 授權／權利 |
|---|---|
| 原創工作：選擇、過濾規則、清洗、derived columns、分析、圖表、報告文字、程式碼、文件 | **CC BY-NC-SA 4.0**（見 [`LICENSE`](LICENSE)） |
| GDELT 原始事件資料（同資料集內嘅 GDELT 欄位） | GDELT Project 嘅 **Terms of Use**：可用於學術／商業／政府用途，但任何使用或再分發**必須引用 GDELT Project 同連結 https://www.gdeltproject.org/**（見 [`NOTICE.md`](NOTICE.md)） |
| 新聞報導（`SOURCEURL` 指向嘅文章） | 各出版商版權；本 repo **冇轉載全文**，只保留 GDELT metadata／URL／短事實摘要 |
| HKIA、政府新聞網、獨立委員會等外部事實 | 各來源版權；只作時間對照，已列明出處（見 [`CITATIONS.md`](CITATIONS.md)） |
| Plotly.js | MIT；由 CDN 載入，冇喺 repo 內再分發 |

**原創工作唔包括** GDELT 原始資料、新聞文章、官方新聞稿或其他第三方素材。呢啲內容跟隨原本版權／使用條款，唔會因為本 repo 嘅 CC BY-NC-SA 授權而改變。

GitHub 嘅自動 license 標籤目前冇列出 CC BY-NC-SA 4.0，所以介面可能會顯示「Other」；呢個唔影響授權效力，具法律效力嘅條文係 [`LICENSE`](LICENSE) 嘅標準全文。

## 引用

如果你用呢個 repo／資料集，請同時引用：

1. **GDELT Project** — https://www.gdeltproject.org/（及 GDELT Terms of Use）。
2. **本項目** — `tungsiyiuhk. (2026). 香港喺全球新聞入面（2017–2026）— GDELT 十年事件分析. GitHub: https://github.com/tungsiyiuhk/hk-gdelt-2026`.

更完整嘅引用格式、來源 URL 同 access date 見 [`CITATIONS.md`](CITATIONS.md)。

## 限制（必讀）

- GDELT 係**自動事件抽取**，會有分類、地理編碼、行為者編碼錯誤。
- 「事件」係新聞 mention，唔係實際事件數；同一單新聞可以抽成多條事件。
- 「文章數」（`NumArticles`）係 GDELT 對事件嘅聚合，唔係我哋逐篇爬出嚟嘅。
- 2025-06-15 至 2025-07-01 共 17 日完全缺失；2022-11-10、2023-03-23、2025-06-14 只有部分時段。
- 2026 年數據截至 12 月 17 日；近期事件可能未完整入庫。
- `SOURCEURL` 只係每條事件嘅其中一篇報導，唔代表全部媒體。
- 好多事件冇 Actor1／Actor2 國家編碼；actor 分析只覆蓋有編碼嘅事件。
- 呢份報告唔會就個別事件嘅成因下結論；「同期大事」只作時間對照。

完整討論見 [`METHODOLOGY.md`](METHODOLOGY.md) 同報告「數據質素」一節。

## AI-work 同人類角色

- **人類（@tungsiyiuhk）**：提出研究問題、提供項目方向、審閱結果、決定是否公開。
- **AI agent（DeepSeek Harness）**：資料下載／解壓／過濾、清理、分析、圖表、報告、程式碼、文件，以及呢個 repo 嘅整理。
- 本 repo **所有原創工作**都係喺上述人類指示下由 AI 產生；呢個聲明係 repo 嘅核心 metadata，亦已寫入 GitHub 描述。

## 私隱同資料倫理

- 本 repo 只使用公開嘅 GDELT 事件資料同公開來源 URL；**冇包含任何個人私下資料**。
- 所有 `SOURCEURL` 都係公開新聞連結；冇轉載新聞全文。
- 如果你係權利人，認為某段短摘錄／某個連結需要處理，請開 GitHub issue；我會按原版權要求處理。

## 鳴謝

- **GDELT Project**：開放事件資料庫。冇 GDELT，呢個項目唔可能成立。
- 所有被 GDELT 引用嘅新聞來源、HKIA、政府新聞網、獨立委員會等公開資料。
- 所有開源工具：Python、DuckDB、pandas、PyArrow、Plotly、Jinja2、awk、GitHub。

## 聯絡

- GitHub Issues：https://github.com/tungsiyiuhk/hk-gdelt-2026/issues
- 請盡量用 issue 討論數據、方法、復現或權利問題；唔好喺 public issue 貼個人資料。
