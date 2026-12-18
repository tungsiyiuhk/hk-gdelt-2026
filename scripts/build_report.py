#!/usr/bin/env python3
import argparse, json, os, html
import pandas as pd, numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import report_sections

FONT = "Noto Sans CJK TC, Noto Sans TC, PingFang HK, Microsoft JhengHei, sans-serif"
C = {
    'hk':'#0d3b66','sg':'#2f9e6f','tw':'#e86a33','mc':'#8a6d3b',
    'blue':'#2b6cb0','green':'#2f9e6f','orange':'#e86a33','red':'#c53030',
    'grey':'#a8b6c4','ink':'#18222d','muted':'#5c6876','grid':'#e7edf3'
}
CONFIG = {'displaylogo': False, 'displayModeBar': 'hover', 'responsive': True}

def style(fig, title=None, height=390, legend=True, margin=None):
    layout = dict(
        font=dict(family=FONT, size=13, color=C['ink']),
        title=dict(text=title, font=dict(size=16, color=C['ink']), x=0, xanchor='left'),
        height=height,
        margin=margin or dict(l=65, r=30, t=72 if title else 30, b=50),
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        hovermode='x unified',
        xaxis=dict(showgrid=False, linecolor='#cfd8e3', ticks='outside'),
        yaxis=dict(gridcolor=C['grid'], zeroline=False, linecolor='#cfd8e3', ticks='outside'),
        legend=dict(orientation='h', y=1.08, x=0, font=dict(size=12)) if legend else None,
    )
    fig.update_layout(**layout)
    return fig

def fig_html(fig, div_id):
    return '<div class="chart">' + fig.to_html(full_html=False, include_plotlyjs=False, div_id=div_id, config=CONFIG) + '</div>'

def fig_trend(monthly, cal):
    months = pd.date_range('2017-01-01','2026-12-01', freq='MS')
    m = monthly.copy()
    m['month'] = pd.to_datetime(m['month'] + '-01')
    m = m.set_index('month').reindex(months).reset_index().rename(columns={'index':'month'})
    cal = cal.copy(); cal['month'] = pd.to_datetime(cal['date']).dt.to_period('M').dt.to_timestamp()
    cov = cal.groupby('month').agg(days=('has_data','sum'), full=('coverage_fraction','sum')).reset_index()
    m = m.merge(cov, on='month', how='left')
    m['events_per_day'] = m['events'] / m['full'].replace(0, np.nan)
    m['roll'] = m['events_per_day'].rolling(12, min_periods=6).mean()
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=m['month'], y=m['events_per_day'], mode='lines', name='每月平均每日事件數',
                             line=dict(color=C['hk'], width=1.3, shape='spline'), opacity=0.45,
                             hovertemplate='%{x|%Y-%m}<br>平均每日 %{y:.1f} 宗<extra></extra>'))
    fig.add_trace(go.Scatter(x=m['month'], y=m['roll'], mode='lines', name='12 個月移動平均',
                             line=dict(color=C['orange'], width=3, shape='spline'),
                             hovertemplate='%{x|%Y-%m}<br>12 個月移動平均 %{y:.1f} 宗<extra></extra>'))
    fig.add_vrect(x0='2025-06-15', x1='2025-07-01', fillcolor='#c94a4a', opacity=0.16, line_width=0,
                  annotation_text='GDELT 缺 17 日', annotation_position='top left',
                  annotation_font_size=11, annotation_font_color='#8a2b2b')
    fig.update_xaxes(nticks=10, tickformat='%Y', showgrid=False)
    fig.update_yaxes(title='平均每日事件數', rangemode='tozero')
    style(fig, '香港相關事件：每月平均每日事件數（2017–2026）', height=410)
    fig.update_layout(legend=dict(orientation='h', y=1.09, x=0))
    return fig

def fig_quad(quadm):
    q = quadm.copy()
    q['month'] = pd.to_datetime(q['month'] + '-01')
    p = q.pivot_table(index='month', columns='quad', values='events', aggfunc='sum').fillna(0)
    labels = {1:'言語合作',2:'實質合作',3:'言語衝突',4:'實質衝突'}
    colors = {1:'#2b6cb0',2:'#2f9e6f',3:'#dd6b20',4:'#c53030'}
    tot = p.sum(axis=1).replace(0, np.nan)
    fig = go.Figure()
    for k in [1,2,3,4]:
        if k not in p.columns: continue
        share = (p[k]/tot).fillna(0)
        fig.add_trace(go.Scatter(x=p.index, y=share, mode='lines', name=labels[k], stackgroup='one', groupnorm='',
                                 line=dict(width=0.4, color=colors[k]), fillcolor=colors[k],
                                 hovertemplate='%{x|%Y-%m}<br>'+labels[k]+'：%{y:.1%}<extra></extra>'))
    fig.update_xaxes(nticks=10, tickformat='%Y')
    fig.update_yaxes(title='事件類別佔比', tickformat='0%', range=[0,1])
    style(fig, '事件類別組成：合作 vs 衝突', height=410)
    return fig

def fig_codes(codes):
    c = codes.head(12).iloc[::-1]
    fig = go.Figure(go.Bar(x=c['events'], y=c['label'], orientation='h',
                           marker_color=C['blue'], text=c['events'], textposition='outside',
                           hovertemplate='%{y}<br>%{x:,} 宗事件<extra></extra>'))
    fig.update_xaxes(title='事件數')
    fig.update_yaxes(automargin=True)
    style(fig, '最常見事件類型（CAMEO Root Code）', height=430, margin=dict(l=150, r=70, t=72, b=50))
    fig.update_layout(showlegend=False)
    return fig

def fig_actors(ac):
    a = ac[ac['country']!=''].head(12).iloc[::-1]
    colors = [C['hk'] if x=='HKG' else (C['red'] if x=='CHN' else (C['orange'] if x=='USA' else C['grey'])) for x in a['country']]
    fig = go.Figure(go.Bar(x=a['events'], y=a['label'], orientation='h', marker_color=colors,
                           text=a['events'], textposition='outside',
                           hovertemplate='%{y}<br>%{x:,} 宗事件涉及<extra></extra>'))
    fig.update_xaxes(title='事件數（涉及該國）')
    fig.update_yaxes(automargin=True)
    style(fig, '最常出現嘅行為者國家／地區', height=430, margin=dict(l=120, r=70, t=72, b=50))
    fig.update_layout(showlegend=False)
    return fig

def fig_actor_trend(acy, yearly, top_n=5):
    top = acy.groupby('country')['events'].sum().sort_values(ascending=False).head(top_n).index.tolist()
    ytot = yearly.set_index('year')['events'].to_dict()
    a = acy[acy['country'].isin(top)].copy()
    a['share'] = a.apply(lambda r: r['events']/ytot.get(r['year'], np.nan), axis=1)
    fig = go.Figure()
    palette = [C['hk'],C['red'],C['orange'],C['green'],C['mc'],C['blue']]
    for i,cc in enumerate(top):
        d = a[a['country']==cc].sort_values('year')
        label = {'CHN':'中國','USA':'美國','HKG':'香港','GBR':'英國','TWN':'台灣','JPN':'日本','PHL':'菲律賓'}.get(cc,cc)
        fig.add_trace(go.Scatter(x=d['year'], y=d['share'], mode='lines+markers', name=label,
                                 line=dict(color=palette[i%len(palette)], width=2.4),
                                 hovertemplate='%{x}<br>'+label+'：%{y:.1%}<extra></extra>'))
    fig.update_xaxes(tickmode='linear', dtick=1)
    fig.update_yaxes(title='涉及該國嘅事件佔比', tickformat='0%')
    style(fig, '行為者國家參與度變化', height=410)
    fig.update_layout(legend=dict(orientation='h', y=1.09, x=0))
    return fig

def fig_pairs(pairs, ac, n=9):
    top = ac[ac['country']!=''].head(n)['country'].tolist()
    labels = []
    for x in top:
        labels.append({'CHN':'中國','USA':'美國','HKG':'香港','GBR':'英國','TWN':'台灣','JPN':'日本','PHL':'菲律賓','IDN':'印尼','THA':'泰國'}.get(x,x))
    p = pairs.copy()
    p = p[p['c1'].isin(top) & p['c2'].isin(top)]
    mat = pd.DataFrame(0, index=top, columns=top, dtype=int)
    for _,r in p.iterrows():
        mat.loc[r['c1'], r['c2']] = int(r['events'])
    fig = go.Figure(go.Heatmap(z=mat.values, x=labels, y=labels, colorscale='Blues',
                               text=mat.values, texttemplate='%{text}', showscale=False,
                               hovertemplate='%{y} → %{x}<br>%{z:,} 宗<extra></extra>'))
    fig.update_yaxes(autorange='reversed')
    style(fig, '行為者國家配對（Actor 1 → Actor 2）', height=430, margin=dict(l=80, r=30, t=72, b=70))
    return fig

def fig_tone(monthly):
    m = monthly.copy(); m['month'] = pd.to_datetime(m['month'] + '-01')
    m = m.set_index('month').reindex(pd.date_range('2017-01-01','2026-12-01', freq='MS')).reset_index().rename(columns={'index':'month'})
    m['roll'] = m['avg_tone'].rolling(12, min_periods=6).mean()
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=m['month'], y=m['avg_tone'], mode='lines', name='每月平均語調', line=dict(color=C['hk'], width=1.1, shape='spline'), opacity=0.4,
                             hovertemplate='%{x|%Y-%m}<br>平均語調 %{y:.2f}<extra></extra>'))
    fig.add_trace(go.Scatter(x=m['month'], y=m['roll'], mode='lines', name='12 個月移動平均', line=dict(color=C['orange'], width=3, shape='spline'),
                             hovertemplate='%{x|%Y-%m}<br>12 個月移動平均 %{y:.2f}<extra></extra>'))
    fig.add_hline(y=0, line_dash='dot', line_color='#9aa7b6')
    fig.update_xaxes(nticks=10, tickformat='%Y')
    fig.update_yaxes(title='GDELT AvgTone')
    style(fig, '報導語調：每年平均（負數＝偏負面）', height=390)
    return fig

def fig_sources(src):
    s = src.head(15).iloc[::-1]
    colors = [C['hk'] if str(d).endswith('.hk') else C['grey'] for d in s['source_domain']]
    total = src['events'].sum()
    fig = go.Figure(go.Bar(x=s['events'], y=s['source_domain'], orientation='h', marker_color=colors,
                           text=s['events'], textposition='outside',
                           hovertemplate='%{y}<br>%{x:,} 宗事件<extra></extra>'))
    fig.update_xaxes(title='事件數')
    fig.update_yaxes(automargin=True)
    style(fig, '最常見嘅消息來源網域', height=460, margin=dict(l=190, r=70, t=72, b=50))
    fig.update_layout(showlegend=False)
    return fig

def fig_source_share(hk, top10):
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=hk['year'], y=hk['hk_domain_share'], mode='lines+markers', name='.hk 網域',
                             line=dict(color=C['hk'], width=2.5), hovertemplate='%{x}<br>.hk 網域：%{y:.1%}<extra></extra>'))
    fig.update_yaxes(title='.hk 網域事件佔比', tickformat='0%')
    fig.update_xaxes(tickmode='linear', dtick=1)
    style(fig, '消息來源：.hk 網域佔比', height=350)
    fig.update_layout(showlegend=False)
    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(x=top10['year'], y=top10['top10_share'], mode='lines+markers', name='Top 10 網域',
                              line=dict(color=C['orange'], width=2.5), hovertemplate='%{x}<br>Top 10 網域：%{y:.1%}<extra></extra>'))
    fig2.update_yaxes(title='Top 10 網域事件佔比', tickformat='0%')
    fig2.update_xaxes(tickmode='linear', dtick=1)
    style(fig2, '消息來源：Top 10 網域集中度', height=350)
    fig2.update_layout(showlegend=False)
    return fig, fig2

def fig_attention(att):
    a = att.copy(); a['date'] = pd.to_datetime(a['date'])
    cols = [('HK_share_per_1000','香港',C['hk']),('SN_share_per_1000','新加坡',C['sg']),('TW_share_per_1000','台灣',C['tw']),('MC_share_per_1000','澳門',C['mc'])]
    fig = go.Figure()
    for col,label,color in cols:
        y = a[col].rolling(12, min_periods=6).mean()
        fig.add_trace(go.Scatter(x=a['date'], y=y, mode='lines', name=label, line=dict(color=color, width=2.5),
                                 hovertemplate='%{x|%Y-%m}<br>'+label+'：%{y:.2f} 宗/千宗<extra></extra>'))
    fig.update_xaxes(nticks=10, tickformat='%Y')
    fig.update_yaxes(title='每 1,000 宗全球事件中嘅佔比')
    style(fig, '邊個地方最受國際新聞注目？（12 個月移動平均）', height=410)
    fig.update_layout(legend=dict(orientation='h', y=1.09, x=0))
    return fig

def fig_locations(loc):
    d = loc.copy()
    d['short'] = d['location'].str.split(',').str[0].str.strip()
    d = d[~d['short'].isin(['Hong Kong','Hong Kong Special Administrative Region']) & ~d['short'].str.contains('general', case=False, na=False)]
    d = d.groupby('short', as_index=False)['events'].sum().sort_values('events', ascending=False).head(15).iloc[::-1]
    fig = go.Figure(go.Bar(x=d['events'], y=d['short'], orientation='h', marker_color=C['blue'],
                           text=d['events'], textposition='outside',
                           hovertemplate='%{y}<br>%{x:,} 宗事件<extra></extra>'))
    fig.update_xaxes(title='事件數')
    fig.update_yaxes(automargin=True)
    style(fig, '香港入面：最常被報導嘅具體地點', height=440, margin=dict(l=180, r=70, t=72, b=50))
    fig.update_layout(showlegend=False)
    return fig

def fig_coverage(cal):
    d = cal.copy(); d['date'] = pd.to_datetime(d['date'])
    d['year'] = d['date'].dt.year; d['month'] = d['date'].dt.month
    cov = d.groupby(['year','month'])['coverage_fraction'].mean().unstack().reindex(columns=range(1,13))
    months = ['1月','2月','3月','4月','5月','6月','7月','8月','9月','10月','11月','12月']
    fig = go.Figure(go.Heatmap(z=cov.values, x=months, y=[str(y) for y in cov.index],
                               zmin=0, zmax=1, colorscale=[[0,'#f3e6e6'],[0.5,'#f7c98b'],[1,'#2f9e6f']],
                               text=[[f'{v:.0%}' if pd.notna(v) else '' for v in row] for row in cov.values],
                               texttemplate='%{text}', showscale=True,
                               colorbar=dict(title='覆蓋率', tickformat='0%'),
                               hovertemplate='%{y} 年 %{x}<br>覆蓋率 %{z:.0%}<extra></extra>'))
    style(fig, '數據覆蓋率：每月有幾多日有 GDELT 事件檔', height=420, margin=dict(l=60, r=40, t=72, b=40))
    fig.update_yaxes(autorange='reversed')
    return fig

def fig_lag(lag):
    edges=[0,1,7,30,90,365,99999]; labels=['同日','1–7 日','8–30 日','31–90 日','91–365 日','>365 日']
    lag = lag.copy()
    lag['bin'] = pd.cut(lag['lag_days'], bins=edges, right=True, labels=labels, include_lowest=True)
    g = lag.groupby('bin', observed=False)['events'].sum().reindex(labels).fillna(0)
    fig = go.Figure(go.Bar(x=labels, y=g.values, marker_color=C['blue'], text=[f'{int(v):,}' for v in g.values], textposition='outside',
                           hovertemplate='%{x}<br>%{y:,} 宗<extra></extra>'))
    fig.update_yaxes(title='事件數', type='log')
    style(fig, '報導日期同事件日期相差幾耐？', height=360)
    fig.update_layout(showlegend=False)
    return fig

def load(analysis):
    def rd(name):
        return pd.read_csv(os.path.join(analysis, name))
    d = {}
    for name in ['monthly_events','quad_monthly','yearly_events','event_codes','actor_countries','actor_countries_yearly',
                 'actor_pairs','actor_names','source_domains','source_hk_share_yearly','attention_monthly',
                 'hk_locations','lag_distribution','top_days_by_events','top_days_by_articles','top_days_top_codes',
                 'top_days_top_actors','yearly_top_codes','yearly_top_actors','source_top10_share_yearly',
                 'daily_calendar','top10_source_domains']:
        p = os.path.join(analysis, name+'.csv')
        d[name] = rd(name+'.csv') if os.path.exists(p) else pd.DataFrame()
    with open(os.path.join(analysis,'summary.json')) as f:
        d['summary'] = json.load(f)
    for extra in ['quality']:
        p = os.path.join(analysis, extra+'.json')
        d[extra] = json.load(open(p)) if os.path.exists(p) else None
    return d

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--analysis', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--template', default=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'report', 'template.html'))
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    d = load(args.analysis)
    figs = {}
    figs['trend'] = fig_html(fig_trend(d['monthly_events'], d['daily_calendar']), 'fig_trend')
    figs['quad'] = fig_html(fig_quad(d['quad_monthly']), 'fig_quad')
    figs['codes'] = fig_html(fig_codes(d['event_codes']), 'fig_codes')
    figs['actors'] = fig_html(fig_actors(d['actor_countries']), 'fig_actors')
    figs['actor_trend'] = fig_html(fig_actor_trend(d['actor_countries_yearly'], d['yearly_events']), 'fig_actor_trend')
    figs['pairs'] = fig_html(fig_pairs(d['actor_pairs'], d['actor_countries']), 'fig_actor_pairs')
    figs['tone'] = fig_html(fig_tone(d['monthly_events']), 'fig_tone')
    figs['sources'] = fig_html(fig_sources(d['source_domains']), 'fig_sources')
    f1, f2 = fig_source_share(d['source_hk_share_yearly'], d['source_top10_share_yearly'])
    figs['source_hk'] = fig_html(f1, 'fig_source_hk')
    figs['source_top10'] = fig_html(f2, 'fig_source_top10')
    figs['attention'] = fig_html(fig_attention(d['attention_monthly']), 'fig_attention')
    figs['locations'] = fig_html(fig_locations(d['hk_locations']), 'fig_locations')
    figs['coverage'] = fig_html(fig_coverage(d['daily_calendar']), 'fig_coverage')
    figs['lag'] = fig_html(fig_lag(d['lag_distribution']), 'fig_lag')
    quality = d.get('quality') or {}
    content = report_sections.build_sections(d, figs, quality=quality)
    n_events = d['summary'].get('n_events', 0)
    n_sources = len(d['source_domains'])
    cov = d['summary'].get('coverage', {})
    title = '香港喺全球新聞入面（2017–2026）'
    subtitle = "由 GDELT 2017–2026 年每日事件檔整理出香港喺國際新聞入面嘅十年紀錄。"
    eyebrow = "HONG KONG IN THE WORLD'S NEWS · 2017–2026"
    gap_days = len(d['summary'].get('gap_coverage', []))
    primary_files = cov.get('files', 0) - gap_days
    meta_html = ''.join(f'<span>{x}</span>' for x in [
        '2026-12-19', 'GDELT 1.0 / 2.0', f"{primary_files:,} 個每日檔 + {gap_days} 日缺口補齊", f"{cov.get('days_missing',0)} 日全缺", f"{cov.get('days_with_data',0):,} 日有數據"])
    kpis = [
        (f'{primary_files:,} 個', 'GDELT 每日檔'),
        (f"{cov.get('days_with_data',0):,} 日", f"有數據（{(cov.get('days_with_data',0)/cov.get('days',1)):.1%}）"),
        (f'{n_events:,}', '香港相關事件'),
        (f'{n_sources:,}', '來源網域'),
    ]
    kpis_html = ''.join(f'<div class="kpi"><div class="num">{v}</div><div class="lab">{l}</div></div>' for v,l in kpis)
    from jinja2 import Environment, FileSystemLoader
    env = Environment(loader=FileSystemLoader(os.path.dirname(args.template)))
    tpl = env.get_template(os.path.basename(args.template))
    html_out = tpl.render(title=title, description=subtitle, eyebrow=eyebrow, subtitle=subtitle,
                          meta_html=meta_html, kpis_html=kpis_html, content_html=content,
                          repo_blob=report_sections.REPO_BLOB,
                          footer_note='本報告嘅原創分析、程式碼同圖表由 AI agent（DeepSeek Harness）喺人類指示下生成；GDELT 資料跟隨 GDELT 使用條款；第三方內容跟隨原版權，只作非商業學術分析用途。')
    open(os.path.join(args.out,'index.html'),'w').write(html_out)
    print('wrote', os.path.join(args.out,'index.html'))

if __name__ == '__main__':
    main()
