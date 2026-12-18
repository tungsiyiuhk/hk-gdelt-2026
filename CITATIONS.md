# Citations and sources

## 1. GDELT Project (data source)

- **GDELT Project homepage:** https://www.gdeltproject.org/
- **GDELT Terms of Use:** https://www.gdeltproject.org/about.html#termsofuse
- **GDELT Event Database documentation:** https://www.gdeltproject.org/data.html
- **GDELT 1.0 daily event files:** https://data.gdeltproject.org/events/YYYYMMDD.export.CSV.zip
- **GDELT 2.0 15-minute event files:** https://data.gdeltproject.org/gdeltv2/YYYYMMDDHHMMSS.export.CSV.zip
- **GDELT 2.0 master file list:** https://data.gdeltproject.org/gdeltv2/masterfilelist.txt

Any use or redistribution of GDELT data must cite the GDELT Project and link to
https://www.gdeltproject.org/. This repository does so here, in the README, and in
the report footer.

## 2. Official factual sources used for chronology in the report

These sources are used only as short factual references for the report's
"同期大事" box; they are not used to infer causation.

1. Hong Kong International Airport, press release, 2019-08-13:
   https://www.hongkongairport.com/en/media-centre/press-release/2019/pr_1348
2. HKSAR Government, "National Security Law gazetted", 2020-06-30:
   https://www.news.gov.hk/eng/2020/06/20200630/20200630_185104_571.html
3. HKSAR Government, "Legislative Council passes Safeguarding National Security
   Bill", 2024-03-19:
   https://www.news.gov.hk/eng/2024/03/20240319/20240319_191521_516.html
4. Independent Committee report on the Wang Fuk Court fire, 2025-11-26:
   https://www.ic-wangfukcourtfire.gov.hk/pdf/docs/Opening-Address-(Eng)-Relevant-Bureaux-and-Departments-of-Government_20260324.pdf

## 3. News article URLs inside the dataset

The final dataset's `SOURCEURL` column contains the public URL of one news article
associated with each event. These URLs point to third-party publishers; the
articles are not reproduced. Use of those URLs must respect the publishers'
terms and copyright. The report aggregates source domains and does not reproduce
article text.

## 4. Software

- **Python**, https://www.python.org/
- **DuckDB**, https://duckdb.org/
- **pandas**, https://pandas.pydata.org/
- **PyArrow**, https://arrow.apache.org/
- **Plotly**, https://plotly.com/python/ and Plotly.js (MIT), loaded via
  https://cdn.plot.ly/plotly-4.1.1.min.js
- **Jinja2**, https://jinja.palletsprojects.com/
- **GNU awk**, https://www.gnu.org/software/gawk/
- **GitHub**, https://github.com/

## 5. How to cite this repository

If you use the code, the cleaned dataset, the derived fields, the analysis, or
the report, please cite both GDELT and this repository:

> GDELT Project. (2026). *The GDELT Project*. https://www.gdeltproject.org/
>
> tungsiyiuhk. (2026). *香港喺全球新聞入面（2017–2026）— GDELT 十年事件分析*.
> GitHub: https://github.com/tungsiyiuhk/hk-gdelt-2026

The original work is licensed **CC BY-NC-SA 4.0**; see [LICENSE](LICENSE). GDELT
data, news articles, and official sources are not original work and follow their
own terms; see [NOTICE.md](NOTICE.md).

## 6. Access date

GDELT files and sources were accessed on 2026-12-19 (Asia/Hong_Kong). The GDELT
files are updated continuously; a later rebuild may not reproduce the exact
2025-2026 tail of the dataset.

## 7. AI-work

The original work in this repository was produced by an AI agent (DeepSeek
Harness) under human direction. See [README.md](README.md) and [NOTICE.md](NOTICE.md).
