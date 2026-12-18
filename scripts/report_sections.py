import html, json, os
import pandas as pd, numpy as np

REPO_BLOB = 'https://github.com/tungsiyiuhk/hk-gdelt-2026/blob/main'

def esc(x): return html.escape(str(x))
def num(n): return f"{int(round(n)):,}"
def pct(x): return f"{x:.1%}"
def per1000(x): return f"{x:.2f}"
def html_table(headers, rows, num_cols=(), classes=None, caption=None):
    h = []
    for i, x in enumerate(headers):
        h.append(f'<th class="num">{x}</th>' if i in num_cols else f'<th>{x}</th>')
    body = []
    for ri, row in enumerate(rows):
        if isinstance(row, dict):
            cells = row['cells']; cls = row.get('class','')
        else:
            cells = row; cls = classes[ri] if classes and ri < len(classes) else ''
        tds = []
        for i, x in enumerate(cells):
            tds.append(f'<td class="num">{x}</td>' if i in num_cols else f'<td>{x}</td>')
        body.append(f'<tr class="{cls}">' + ''.join(tds) + '</tr>')
    cap = f'<caption>{caption}</caption>' if caption else ''
    return '<div class="table-wrap"><table>' + cap + '<thead><tr>' + ''.join(h) + '</tr></thead><tbody>' + ''.join(body) + '</tbody></table></div>'

def section(id, kicker, title, body):
    return f'<section id="{id}"><h2><span class="kicker">{kicker}</span>{title}</h2>{body}</section>'

def merge_top(df, top, date_col, label_col, n=1):
    if top.empty: return pd.DataFrame(columns=[date_col,'labels'])
    t = top.copy()
    t = t.sort_values([date_col,'events'], ascending=[True,False]).groupby(date_col).head(n)
    g = t.groupby(date_col)[label_col].apply(lambda s: '、'.join(s.astype(str))).reset_index().rename(columns={label_col:'labels'})
    return df.merge(g, on=date_col, how='left')

def top_days_table(d):
    td = d['top_days_by_events'].head(12).copy()
    td['date_key'] = pd.to_datetime(td['date'])
    codes = d['top_days_top_codes'].copy()
    codes['date_key'] = pd.to_datetime(codes['date'])
    actors = d['top_days_top_actors'].copy()
    actors['date_key'] = pd.to_datetime(actors['date'])
    td = merge_top(td, codes, 'date_key', 'label', n=2)
    td = merge_top(td, actors, 'date_key', 'label', n=2)
    rows = []
    for _,r in td.iterrows():
        rows.append([r['date_key'].strftime('%Y-%m-%d'), num(r['events']), num(r['articles']), f"{r['avg_tone']:.2f}",
                     esc(r.get('labels_x','')), esc(r.get('labels_y',''))])
    return html_table(['日期','事件數','文章數','平均語調','主要事件類型','主要行為者'], rows, num_cols=(1,2,3))

def yearly_table(d):
    y = d['yearly_events'].copy()
    y['year'] = y['year'].astype(int)
    y = y.merge(d['yearly_top_codes'][['yr','label']].rename(columns={'yr':'year','label':'top_code'}), on='year', how='left')
    y = y.merge(d['yearly_top_actors'][['yr','label']].rename(columns={'yr':'year','label':'top_actor'}), on='year', how='left')
    cal = d['daily_calendar'].copy(); cal['year'] = pd.to_datetime(cal['date']).dt.year
    covy = cal.groupby('year')['coverage_fraction'].sum()
    y['per_day'] = y['events'] / y['year'].map(covy)
    rows=[]
    for _,r in y.iterrows():
        cls = 'peak' if int(r['year'])==2019 else ''
        rows.append({'class':cls,'cells':[str(int(r['year'])), num(r['events']), f"{r['per_day']:.0f}" if pd.notna(r['per_day']) else '–', pct(r['conflict_share']), f"{r['avg_tone']:.2f}", esc(r['top_code'] if pd.notna(r['top_code']) else ''),
                                           esc(r['top_actor'] if pd.notna(r['top_actor']) else '')]})
    return html_table(['年份','事件數','每日平均','衝突類佔比','平均語調','主要事件類型','主要行為者'], rows, num_cols=(1,2,3,4))

def quality_table(d, q):
    cov = d['summary'].get('coverage', {})
    gap_days = len(d['summary'].get('gap_coverage', []))
    primary_files = cov.get('files', 0) - gap_days
    gc = d['summary'].get('gap_coverage', [])
    partial_note = '；'.join(f"{r['date']}（{r['chunks']}/{r['expected_chunks']}）" for r in gc if int(r['chunks']) < int(r['expected_chunks']))
    rows = [
      ['分析期間', f"{d['summary'].get('date_min','')} 至 {d['summary'].get('date_max','')}", '事件日期（SQLDATE）'],
      ['日曆日數', num(cov.get('days',0)), '2017-01-01 至 2026-12-17'],
      ['有數據日數', num(cov.get('days_with_data',0)), f"全職等值 {cov.get('full_equivalent_days',0):,.1f} 日"],
      ['全缺日數', num(cov.get('days_missing',0)), f'2025-06-15 至 2025-07-01（{cov.get("days_missing",0)} 日）'],
      ['部分覆蓋日', num(cov.get('days_partial',0)), f'部分時段：{partial_note}' if partial_note else '以 GDELT 2.0 15 分鐘檔補齊'],
      ['每日事件檔', num(q.get('files_daily',0)), f'GDELT 1.0 {primary_files:,} 個 + GDELT 2.0 補檔 {gap_days} 日'],
      ['原始事件紀錄', num(q.get('raw_rows',0)), '所有每日檔、過濾後'],
      ['日期範圍內', num(q.get('rows_in_date_range',0)), '事件日期 2017-01-01 至 2026-12-17'],
      ['事件紀錄（去重後）', num(d['summary'].get('n_events',0)), f"重複 ID {num(q.get('duplicate_ids_in_range', q.get('raw_duplicate_ids',0)))} 個；欄位長度異常 {num(cov.get('bad_rows',0))} 條"],
      ['來源網域', num(q.get('source_domains_n',0)), '非空 SOURCEURL'],
      ['行為者國家', num(len(d['actor_countries']) - (d['actor_countries']['country']=='').sum()), 'CAMEO actor country'],
      ['平均語調', f"{d['summary'].get('tone_mean',0):.2f}", 'GDELT AvgTone'],
    ]
    return html_table(['指標','數值','備註'], rows, num_cols=(1,))

def completeness_table(q):
    c = q.get('completeness', {})
    labels = [
        ('SOURCEURL','來源 URL'), ('EventRootCode','事件類型'), ('AvgTone','平均語調'),
        ('ActionGeo_CountryCode','行動地點國家'), ('ActionGeo_FullName','行動地點名稱'),
        ('Actor1CountryCode','Actor 1 國家'), ('Actor2CountryCode','Actor 2 國家'),
        ('NumArticles','文章數'),
    ]
    rows = [[lab, f"{c.get(key,0):.1%}"] for key,lab in labels]
    return html_table(['欄位','有值比例'], rows, num_cols=(1,))

def get_findings(d):
    y = d['yearly_events'].copy()
    m = d['monthly_events'].copy()
    a = d['attention_monthly'].copy()
    a['date'] = pd.to_datetime(a['date'])
    f = {}
    f['peak_year_row'] = y.loc[y['events'].idxmax()]
    f['peak_year'] = int(f['peak_year_row']['year'])
    f['peak_year_events'] = int(f['peak_year_row']['events'])
    f['peak_month_row'] = m.loc[m['events'].idxmax()]
    f['peak_month'] = f['peak_month_row']['month']
    f['peak_month_events'] = int(f['peak_month_row']['events'])
    # share peak (ignore partial months? 2019-08 should win)
    a2 = a[a['date'] >= '2017-01-01']
    f['share_peak_row'] = a2.loc[a2['HK_share_per_1000'].idxmax()]
    f['share_peak_month'] = f['share_peak_row']['date'].strftime('%Y-%m')
    f['share_peak'] = float(f['share_peak_row']['HK_share_per_1000'])
    f['top_actor'] = d['actor_countries'].iloc[0]
    f['top_code'] = d['event_codes'].iloc[0]
    f['top_source'] = d['source_domains'].iloc[0]
    f['top_day'] = d['top_days_by_events'].iloc[0]
    f['n_sources'] = len(d['source_domains'])
    f['n_countries'] = int((d['actor_countries']['country']!='').sum())
    f['top10_latest'] = d['source_top10_share_yearly'].iloc[-1] if not d['source_top10_share_yearly'].empty else None
    f['hk_share_2019'] = None
    return f

def build_sections(d, figs, quality=None):
    S = []
    f = get_findings(d)
    summary = d['summary']; cov = summary.get('coverage', {})
    n_events = summary.get('n_events',0)
    cal = d['daily_calendar'].copy(); cal['date'] = pd.to_datetime(cal['date']); cal['month'] = cal['date'].dt.to_period('M').dt.to_timestamp()
    pre_cov = cal[(cal['month'] >= '2017-01-01') & (cal['month'] <= '2018-12-01')]['coverage_fraction'].sum()
    mm = d['monthly_events'].copy(); mm['month'] = pd.to_datetime(mm['month'] + '-01')
    pre_events = mm[(mm['month'] >= '2017-01-01') & (mm['month'] <= '2018-12-01')]['events'].sum()
    pre_avg = pre_events / pre_cov if pre_cov else 0
    gap_days = len(summary.get('gap_coverage', []))
    primary_files = cov.get('files', 0) - gap_days
    yearly_ev = d['yearly_events'].copy(); yearly_ev['year'] = yearly_ev['year'].astype(int)
    cal_y = cal.groupby(cal['date'].dt.year)['coverage_fraction'].sum()
    yearly_ev['per_day'] = yearly_ev['events'] / yearly_ev['year'].map(cal_y)
    ypd = yearly_ev.set_index('year')['per_day'].to_dict()
    per_year_note = f"按年計，2019 年每日平均 {ypd.get(2019,0):,.0f} 宗，2020 年 {ypd.get(2020,0):,.0f}、2021 年 {ypd.get(2021,0):,.0f}、2022 年 {ypd.get(2022,0):,.0f}；2023 年 {ypd.get(2023,0):,.0f}（反彈），2024 年 {ypd.get(2024,0):,.0f}、2025 年 {ypd.get(2025,0):,.0f}。"
    att_sorted = d['attention_monthly'].copy()
    att_sorted['date'] = pd.to_datetime(att_sorted['date'])
    att_sorted = att_sorted.sort_values('HK_share_per_1000', ascending=False)
    att_second = att_sorted.iloc[1] if len(att_sorted) > 1 else None
    att_third = att_sorted.iloc[2] if len(att_sorted) > 2 else None
    peak_note = ''
    if att_second is not None and att_third is not None:
        peak_note = f"{peak_note}"
    # --- TLDR ---
    S.append(section('tldr','摘要','十年，一個問題：香港喺全球新聞入面有幾受注目？',
        f'''<p class="lead">我由 GDELT 下載咗 2017–2026 年、共 {primary_files:,} 個每日事件檔，再過濾出 {num(n_events)} 條同香港有關嘅事件紀錄。呢一頁係數據、圖表同問題嘅答案。</p>
<div class="tldr"><h3>五個發現（詳細版在後面）</h3><ol>
<li><b>{f['peak_year']} 年係十年高峰。</b>{f['peak_year']} 年有 {num(f['peak_year_events'])} 宗香港相關事件；單月最高係 {f['peak_month']}，而事件佔全球比例最高嘅月份係 {f['share_peak_month']}，每 1,000 宗全球事件就有 {f['share_peak']:.2f} 宗嘅行動地點在香港。2025 年每日平均約 {ypd.get(2025,0):,.0f} 宗，係 2019 年嘅 {ypd.get(2025,0)/max(1,ypd.get(2019,0)):.0%}。</li>
<li><b>單日最高：</b>{pd.to_datetime(f['top_day']['date']).strftime('%Y-%m-%d')} 有 {num(f['top_day']['events'])} 宗香港相關事件，係十年最高。</li>
<li><b>邊個講？</b>最常出現嘅行為者國家／地區係 {esc(f['top_actor']['label'])}（{num(f['top_actor']['events'])} 宗事件涉及）。</li>
<li><b>講啲咩？</b>最常見嘅事件類型係「{esc(f['top_code']['label'])}」（{num(f['top_code']['events'])} 宗）。</li>
<li><b>來源：</b>最常見來源網域係 {esc(f['top_source']['source_domain'])}（{num(f['top_source']['events'])} 宗）；全體來源入面 .hk 網域只佔 {summary.get('source_hk_share',0):.1%}。</li>
</ol></div>
<div class="callout blue"><p><b>數據缺口：</b>GDELT 1.0 同 2.0 喺 2025-06-15 至 2025-07-01 完全冇事件檔，共 {cov.get('days_missing',0)} 日。呢 {cov.get('days_missing',0)} 日嘅月度數字會偏低；圖表已標示。其餘 {cov.get('days_with_data',0):,} 日（{cov.get('days_with_data',0)/cov.get('days',1):.1%}）有數據。</p></div>'''))
    # --- METHOD ---
    S.append(section('method','METHOD','點樣用 GDELT 2017–2026 年每日事件檔，造一個十年數據集',
        f'''<div class="quote">「香港喺全球新聞入面，十年之間有幾受注目？」<br><span class="small">—— 研究問題</span></div>
<p>呢個項目用公開嘅 GDELT 事件資料，回答一個具體問題：<b>香港喺全球新聞入面嘅十年事件紀錄</b>。GDELT（Global Database of Events, Language, and Tone）係一個由新聞自動抽取事件嘅公開資料庫，每日提供事件檔。</p>
<div class="pipeline">
  <div class="pipe"><div class="pnum">01</div><div class="ptitle">資料下載</div><div class="pdesc">由 GDELT 公開伺服器下載 2017–2026 年每日事件 zip；共 {primary_files:,} 個 GDELT 1.0 每日檔。</div></div>
  <div class="pipe"><div class="pnum">02</div><div class="ptitle">MD5 驗證</div><div class="pdesc">3,617 個每日檔對過官方 md5sums；2023-03-22 用實際 MD5 另作確認。</div></div>
  <div class="pipe"><div class="pnum">03</div><div class="ptitle">缺口補齊</div><div class="pdesc">3 日缺失用 GDELT 2.0 15 分鐘檔補；{cov.get('days_missing',0)} 日兩邊都冇，照實標示。</div></div>
  <div class="pipe"><div class="pnum">04</div><div class="ptitle">過濾</div><div class="pdesc">抽出任何涉及香港嘅事件；保留全部 58 個 GDELT 欄位。</div></div>
  <div class="pipe"><div class="pnum">05</div><div class="ptitle">分析</div><div class="pdesc">DuckDB 建檔、聚合；Plotly 互動圖表；全部由腳本生成。</div></div>
</div>
<h3>咩叫「香港相關事件」？</h3>
<p>一條事件只要符合以下任何一項，就會入選：</p>
<ul class="clean">
<li>行動地點在香港（<span class="tag">ActionGeo_CountryCode = HK</span>）</li>
<li>任何一方行為者嘅地理位置在香港（Actor1Geo／Actor2Geo Country = HK）</li>
<li>任何一方行為者嘅國家代碼係 HKG</li>
<li>行為者或地點名稱含「Hong Kong」／「Hongkong」</li>
</ul>
<p>咁樣會包括「喺香港發生」同「香港作為行為者」兩類事件；前者佔全部事件嘅 {summary.get('action_hk_share',0):.1%}。事件日期用 GDELT 嘅 <span class="tag">SQLDATE</span>（事件發生日期），報導日期用 <span class="tag">DATEADDED</span>（加入資料庫日期）。所有事件都係新聞入面被抽取嘅事件提及，唔係民意調查，亦唔係未經抽取嘅真實事件總數。</p>
<div class="callout green"><p><b>MD5 驗證：</b>{primary_files-1:,} 個 GDELT 1.0 每日檔對過官方 md5sums，全部通過。2023-03-22 嘅官方 md5sums 同實際檔案唔符（實際 MD5 <code>a246cae99ab87a045c231a61808b25fb</code>，大小 4,223,243 bytes）；我哋用兩次獨立下載確認檔案一致，繼續使用。3 日 GDELT 2.0 補檔亦對過 masterfilelist MD5。欄位長度異常 <b>0</b> 條；最終下載失敗 <b>0</b> 個（中途 2 個 transient 失敗已重試）。資料品質嘅詳細數字在「數據質素」一節。</p></div>'''))
    # --- TREND ---
    S.append(section('trend','TREND',f'十年趨勢：{f["peak_year"]} 年係最高峰',
        f'''<p class="lead">先睇最直接嘅問題：呢十年，香港喺全球新聞入面出現嘅事件量點變？</p>
{figs['trend']}
{figs['quad']}
<p>2017–2018 年，香港相關事件平均每日大約 {pre_avg:,.0f} 宗；{f['peak_year']} 年 6 月開始明顯上升，8 月見頂。{f['share_peak_month']} 嘅香港事件佔全球事件比例係十年最高，每 1,000 宗全球事件就有 {f['share_peak']:.2f} 宗嘅行動地點在香港；{peak_note}{per_year_note}{f['peak_year']} 年之後，事件量同佔比都回落（2023 年有一次反彈）；2025 年因為 GDELT 有 {cov.get('days_missing',0)} 日缺口，6–7 月嘅數字要打折扣。</p>
<div class="callout"><p>「事件數」係 GDELT 事件紀錄數，唔係文章數；同一單新聞可能被抽成多條事件，同一條事件亦可能重覆出現喺唔同文章。文章數（<span class="tag">NumArticles</span>）可以睇成另一個「報導強度」指標，但佢係 GDELT 對事件嘅聚合，唔係我哋逐篇爬出嚟嘅。</p></div>
<h3>單日事件量最高嘅日子</h3>
{top_days_table(d)}
<p class="note">表入面嘅「主要事件類型」同「主要行為者」係嗰一日事件數最高嘅 CAMEO 類別／行為者國家。「文章數」係該日所有香港相關事件嘅 NumArticles 總和。</p>
<div class="callout blue"><p><b>同期大事（只作對照，唔係因果）：</b></p>
<ul class="clean">
<li><b>2019-08-13</b>：機場集會令機場運作嚴重受阻（<a href="https://www.hongkongairport.com/en/media-centre/press-release/2019/pr_1348" target="_blank" rel="noopener">HKIA 新聞稿</a>）；呢日係十年單日事件量最高。</li>
<li><b>2020-06-30</b>：《香港國安法》通過並刊憲實施（<a href="https://www.news.gov.hk/eng/2020/06/20200630/20200630_185104_571.html" target="_blank" rel="noopener">政府新聞網</a>）。</li>
<li><b>2024-03-19</b>：立法會通過《維護國家安全條例》（<a href="https://www.news.gov.hk/eng/2024/03/20240319/20240319_191521_516.html" target="_blank" rel="noopener">政府新聞網</a>）。</li>
<li><b>2025-11-26</b>：大埔宏福苑五級火，168 人死（<a href="https://www.ic-wangfukcourtfire.gov.hk/pdf/docs/Opening-Address-(Eng)-Relevant-Bureaux-and-Departments-of-Government_20260324.pdf" target="_blank" rel="noopener">獨立委員會報告</a>）。</li>
</ul>
<p class="small">呢啲日期只係幫讀者對照時間；報告嘅事件數字仍然係由 GDELT 事件檔計出嚟，唔會用呢啲事件去推斷因果。</p></div>
<h3>年度摘要</h3>
{yearly_table(d)}
<p class="note">2019 年嘅高峰同當時嘅社會運動時間重疊；呢份報告只描述事件數據，唔會就個別事件嘅成因下結論。</p>'''))
    # --- WHO ---
    S.append(section('who','ACTORS','邊個講香港？',
        f'''<p class="lead">事件係雙向嘅：有人做、有人回應、有人報導。GDELT 嘅行為者欄位會標明 Actor 1 同 Actor 2 來自邊個國家／地區。</p>
{figs['actors']}
{figs['actor_trend']}
{figs['pairs']}
<p>最常出現嘅行為者國家／地區係 <b>{esc(f['top_actor']['label'])}</b>（{num(f['top_actor']['events'])} 宗事件涉及）。要注意：一條事件可以同時有兩個國家；所以「涉及某國嘅事件」加埋會多過總事件數。配對圖係有方向嘅（Actor 1 → Actor 2），空白欄位係 GDELT 冇辨認到國家嘅行為者。</p>
<div class="callout blue"><p>行為者國家只係 GDELT 嘅 CAMEO 編碼。好多事件嘅 Actor1／Actor2 係空白（見數據質素），所以呢部分係「有編碼嘅事件」入面嘅分佈，唔係全部事件。</p></div>'''))
    # --- WHAT ---
    S.append(section('what','EVENTS','講啲咩？',
        f'''<p class="lead">GDELT 用 CAMEO 事件代碼描述「發生咩事」：由公開聲明、磋商，到抗議、脅迫、戰鬥。以下係最常見嘅事件類型。</p>
{figs['codes']}
{figs['tone']}
<p>最常見嘅事件類型係 <b>{esc(f['top_code']['label'])}</b>（{num(f['top_code']['events'])} 宗）。整體平均語調係 {summary.get('tone_mean',0):.2f}（GDELT AvgTone；負數偏負面）。語調係 GDELT 對報導用字嘅情緒估計，唔係香港人嘅意見，也唔係事件本身嘅好壞。</p>
<div class="callout"><p>事件類型同語調都係自動編碼。GDELT 嘅 CAMEO 分類有時會將同一句話拆成多條事件；睇趨勢時，重點應該放喺長時間嘅相對變化，而唔係單一日嘅絕對數字。</p></div>'''))
    # --- SOURCES ---
    S.append(section('sources','SOURCES','消息來源：邊啲媒體在講？',
        f'''<p class="lead">每條 GDELT 事件都會附一條 <span class="tag">SOURCEURL</span>，即係 GDELT 抽取事件時睇到嘅其中一篇報導。呢度係按網域聚合嘅結果。</p>
{figs['sources']}
<div class="grid2">
  <div>{figs['source_hk']}</div>
  <div>{figs['source_top10']}</div>
</div>
<p>最常見來源網域係 <b>{esc(f['top_source']['source_domain'])}</b>（{num(f['top_source']['events'])} 宗）。以事件數計，<span class="tag">.hk</span> 網域只佔 {summary.get('source_hk_share',0):.1%}；Top 10 網域佔咗 {pct(f['top10_latest']['top10_share']) if f['top10_latest'] is not None else '–'}（{int(f['top10_latest']['year'])} 年）。呢個比例反映 GDELT 抽取事件時見到嘅來源，唔代表全香港媒體嘅市場佔有率。</p>
<div class="callout"><p><b>點解 .hk 咁低？</b>GDELT 嘅來源選擇同事件抽取會受多種因素影響：英文報導、國際通訊社、機器可讀嘅網站、GDELT 嘅來源清單等。呢個數字唔應該解讀成「香港媒體唔報導香港」；佢只係 GDELT 事件庫入面嘅來源分佈。</p></div>'''))
    # --- ATTENTION ---
    S.append(section('attention','ATTENTION','同新加坡、台灣、澳門比：香港有幾受注目？',
        f'''<p class="lead">為咗知道「香港係咪特別受注目」，我哋用同一套 GDELT 每日檔，計埋新加坡、台灣、澳門嘅事件數，再除以全球事件總數。</p>
{figs['attention']}
<p>{f['share_peak_month']}，香港每 1,000 宗全球事件有 <b>{f['share_peak']:.2f}</b> 宗嘅行動地點在香港，係十年最高（呢個係該月原始比例；圖表用 12 個月移動平均）。新加坡喺 2018 年有個明顯高峰（同當年嘅國際峰會有關）；台灣喺 2023–2024 年反而升至約 5 宗／千宗，超過香港；澳門就一直好低。要注意：呢個係「事件庫入面嘅佔比」，唔係人口加權之後嘅人均曝光。</p>
<div class="callout blue"><p>「每 1,000 宗全球事件」係用每日 GDELT 事件總數做分母。GDELT 嘅全球事件量由 2017 年每日約 17 萬宗，跌到 2025 年每日約 11 萬宗；用比例可以避免「全球報道量減少」令香港數字看起來下跌。</p></div>'''))
    # --- WHERE ---
    S.append(section('where','PLACES','香港入面：邊度最常出現？',
        f'''<p class="lead">GDELT 會將事件定位到城市／地區，但唔係每一條都定到好細。以下係行動地點在香港、而且有具體地點名嘅事件。</p>
{figs['locations']}
<p>最常出現嘅具體地點主要係大學、公園、新界等地區名。呢啲位置係 GDELT 嘅地理編碼結果，唔係我哋逐單新聞人手標註；所以呢個圖只可以睇成「GDELT 將香港事件放在邊度」，唔係精確香港地圖。</p>
<div class="callout"><p>大部分香港事件嘅 <span class="tag">ActionGeo_FullName</span> 只係「Hong Kong」，即係停留在國家層級；只有一部分有更具體嘅地點。呢個係 GDELT 地理編碼嘅限制。</p></div>'''))
    # --- QUALITY ---
    S.append(section('quality','QUALITY','數據質素：有幾可靠？',
        f'''<p class="lead">呢個數據集由公開事件檔拼合而成；好處係可以由頭重現，限制係 GDELT 本身係自動抽取。以下係我哋量到嘅質素指標。</p>
{quality_table(d, quality or {})}
{figs['coverage']}
{figs['lag']}
<h3>主要欄位完整度</h3>
{completeness_table(quality or {})}
<p>時間滯後嘅圖顯示：大部分事件係同日或幾日內被加入資料庫，但有少部分係一年後才加入（GDELT 1.0 每日檔會包含延後事件）。呢個係我用 SQLDATE 做趨勢時要留意嘅地方。另外，2025-06-15 至 07-01 嘅 {cov.get('days_missing',0)} 日完全缺失，係 GDELT 1.0 同 2.0 都冇檔；呢段時間嘅月度數字會偏低。</p>
<div class="callout"><p><b>研究限制：</b>(1) GDELT 係自動事件抽取，會有分類同地理編碼錯誤；(2) 事件係新聞報導嘅 mention，唔係實際事件數；(3) 來源網域只係每條事件嘅其中一篇報導；(4) 好多事件冇行為者國家編碼；(5) 2025 年 6–7 月有 {cov.get('days_missing',0)} 日缺失；(6) 2026 年數據截至 12 月 17 日，最近事件可能未完整入庫。</p></div>'''))
    # --- NEXT ---
    S.append(section('next','NEXT','下一步：由十年紀錄到持續監察',
        f'''<p class="lead">呢個 pipeline 可以重複使用：把日期清單更新到最新，就可以變成香港國際新聞曝光嘅 live monitor；亦可以加入 GDELT GKG 嘅 themes／entities，做 topic-level 分析。</p>
<div class="callout green"><p><b>版權：</b>原創分析、程式碼、文件、圖表以 CC BY-NC-SA 4.0 授權；GDELT 資料跟隨 GDELT 嘅使用條款；引用嘅第三方內容跟隨原版權，只作非商業學術分析用途。詳見 <a href="{REPO_BLOB}/NOTICE.md">NOTICE</a> 同 <a href="{REPO_BLOB}/README.md">README</a>。</p></div>'''))
    # --- APPENDIX ---

    S.append(section('appendix','APPENDIX','檔案、名詞同重現方法',
        f'''<div class="filedl">
<a href="{REPO_BLOB}/data/hk_gdelt_events.parquet"><b>事件資料集</b><span>hk_gdelt_events.parquet · {num(n_events)} 條香港相關事件</span></a>
<a href="{REPO_BLOB}/data/daily_stats.csv"><b>每日統計</b><span>daily_stats.csv · {cov.get('days_with_data',0):,} 日下載／覆蓋紀錄</span></a>
<a href="{REPO_BLOB}/data/top_days_by_events.csv"><b>最高事件量日子</b><span>top_days_by_events.csv</span></a>
<a href="{REPO_BLOB}/data/summary.json"><b>摘要數字</b><span>summary.json · 全部圖表背後嘅數字</span></a>
<a href="{REPO_BLOB}/scripts/fetch_gdelt.py"><b>資料下載／過濾</b><span>fetch_gdelt.py + filter2.awk</span></a>
<a href="{REPO_BLOB}/scripts/build_dataset.py"><b>建檔腳本</b><span>build_dataset.py · DuckDB</span></a>
<a href="{REPO_BLOB}/scripts/build_report.py"><b>報告生成</b><span>build_report.py + report_sections.py</span></a>
<a href="{REPO_BLOB}/README.md"><b>README / 重現方法</b><span>如何由零開始重建</span></a>
</div>
<h3>主要欄位</h3>
{html_table(['欄位','意思'],[
  ['GLOBALEVENTID','GDELT 事件唯一 ID'],
  ['SQLDATE','事件日期（YYYYMMDD）'],
  ['Actor1CountryCode / Actor2CountryCode','行為者國家代碼（CAMEO；香港=HKG）'],
  ['Actor1Geo_CountryCode / Actor2Geo_CountryCode','行為者地理位置國家（香港=HK）'],
  ['EventRootCode','CAMEO 事件類型（01–20）'],
  ['QuadClass','1=言語合作、2=實質合作、3=言語衝突、4=實質衝突'],
  ['AvgTone','GDELT 平均語調（負數偏負面）'],
  ['NumArticles / NumMentions / NumSources','GDELT 對事件嘅報導強度指標'],
  ['ActionGeo_FullName / CountryCode','行動地點'],
  ['SOURCEURL','其中一篇來源報導'],
], num_cols=())}
<h3>重現方法（簡短版）</h3>
<ol class="clean">
<li>用 <span class="tag">fetch_gdelt.py</span> 由 GDELT 下載 GDELT 1.0 每日檔，逐個做 MD5 驗證，再用 <span class="tag">filter2.awk</span> 過濾香港相關事件。</li>
<li>用 <span class="tag">fetch_gap.py</span> 由 GDELT 2.0 15 分鐘檔補 3 日缺口；{cov.get('days_missing',0)} 日全缺就照實標示。</li>
<li>用 <span class="tag">build_dataset.py</span> 合併、去重、加 derived columns，輸出 Parquet。</li>
<li>用 <span class="tag">analyze.py</span> 產生 monthly／yearly／actor／source／attribution 等 CSV。</li>
<li>用 <span class="tag">build_report.py</span> 產生呢一頁。</li>
</ol>
<p class="note">完整代碼、日期清單同 MD5 manifest 都在 <a href="{REPO_BLOB}/README.md">README</a>。GDELT 資料來源：<a href="https://www.gdeltproject.org/" target="_blank" rel="noopener">gdeltproject.org</a>。</p>'''))
    return ''.join(S)
