#!/usr/bin/env python3
import argparse, json, os, glob
import duckdb, pandas as pd, numpy as np

ROOT_LABELS = {
 '01':'公開聲明', '02':'呼籲', '03':'表達合作意圖', '04':'磋商', '05':'外交合作',
 '06':'物質合作', '07':'提供援助', '08':'讓步', '09':'調查', '10':'要求',
 '11':'不贊成', '12':'拒絕', '13':'威脅', '14':'抗議', '15':'展示武力',
 '16':'減少關係', '17':'脅迫', '18':'攻擊', '19':'戰鬥', '20':'大規模暴力'
}
QUAD_LABELS = {1:'言語合作', 2:'實質合作', 3:'言語衝突', 4:'實質衝突'}
COUNTRY_LABELS = {
 'CHN':'中國','USA':'美國','HKG':'香港','GBR':'英國','TWN':'台灣','JPN':'日本',
 'PHL':'菲律賓','IDN':'印尼','THA':'泰國','SGP':'新加坡','AUS':'澳洲','CAN':'加拿大',
 'FRA':'法國','DEU':'德國','RUS':'俄羅斯','IND':'印度','KOR':'韓國','VNM':'越南',
 'MYS':'馬來西亞','NZL':'紐西蘭','ITA':'意大利','ESP':'西班牙','NLD':'荷蘭',
 'CHE':'瑞士','SWE':'瑞典','ARE':'阿聯酋','SAU':'沙特','ISR':'以色列','TUR':'土耳其',
 'BRA':'巴西','MEX':'墨西哥','ZAF':'南非','MC':'澳門','EUR':'歐洲','SEA':'東南亞',
 'AFR':'非洲','WHS':'西半球','MAD':'馬達加斯加','THA':'泰國'
}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--events', required=True)
    ap.add_argument('--stats-dir', default=None, help='Directory of per-day stats TSVs (from-scratch build)')
    ap.add_argument('--stats-csv', default=None, help='Combined daily_stats.csv (quick re-analysis)')
    ap.add_argument('--gap-coverage', default=None)
    ap.add_argument('--out', required=True)
    ap.add_argument('--start', default='2017-01-01')
    ap.add_argument('--end', default='2026-12-17')
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    con = duckdb.connect()
    con.execute(f"CREATE OR REPLACE VIEW events AS SELECT * FROM read_parquet('{args.events}')")
    q = {}
    q['n_events'] = con.execute("SELECT COUNT(*) FROM events").fetchone()[0]
    q['date_min'], q['date_max'] = con.execute("SELECT min(event_date), max(event_date) FROM events").fetchone()
    q['report_date_min'], q['report_date_max'] = con.execute("SELECT min(report_date), max(report_date) FROM events").fetchone()
    q['n_unique_ids'] = con.execute("SELECT COUNT(DISTINCT GLOBALEVENTID) FROM events").fetchone()[0]
    # monthly
    monthly = con.execute("""
      SELECT strftime(event_date, '%Y-%m') AS month,
             COUNT(*) AS events,
             COUNT(*) FILTER (WHERE action_geo_hk) AS action_hk_events,
             AVG(tone) AS avg_tone,
             SUM(n_articles) AS articles,
             AVG(n_articles) AS articles_per_event
      FROM events GROUP BY 1 ORDER BY 1
    """).df()
    monthly.to_csv(os.path.join(args.out, 'monthly_events.csv'), index=False)
    # quad monthly
    quadm = con.execute("""
      SELECT strftime(event_date, '%Y-%m') AS month, quad, COUNT(*) AS events
      FROM events GROUP BY 1,2 ORDER BY 1,2
    """).df()
    quadm.to_csv(os.path.join(args.out, 'quad_monthly.csv'), index=False)
    # yearly
    yearly = con.execute("""
      SELECT year(event_date) AS year, COUNT(*) AS events,
             COUNT(*) FILTER (WHERE action_geo_hk) AS action_hk_events,
             AVG(tone) AS avg_tone,
             AVG(CASE WHEN quad >= 3 THEN 1 ELSE 0 END) AS conflict_share,
             SUM(n_articles) AS articles
      FROM events GROUP BY 1 ORDER BY 1
    """).df()
    yearly.to_csv(os.path.join(args.out, 'yearly_events.csv'), index=False)
    # event codes
    codes = con.execute("""
      SELECT EventRootCode AS root_code, COUNT(*) AS events, AVG(tone) AS avg_tone
      FROM events WHERE EventRootCode <> '' GROUP BY 1 ORDER BY events DESC
    """).df()
    codes['label'] = codes['root_code'].map(ROOT_LABELS).fillna(codes['root_code'])
    codes.to_csv(os.path.join(args.out, 'event_codes.csv'), index=False)
    # actor slots
    con.execute("""
      CREATE OR REPLACE TEMP TABLE actor_slots AS
      SELECT GLOBALEVENTID, event_date, Actor1CountryCode AS country FROM events WHERE Actor1CountryCode <> ''
      UNION ALL
      SELECT GLOBALEVENTID, event_date, Actor2CountryCode AS country FROM events WHERE Actor2CountryCode <> ''
    """)
    ac = con.execute("""
      SELECT country, COUNT(DISTINCT GLOBALEVENTID) AS events
      FROM actor_slots GROUP BY 1 ORDER BY events DESC
    """).df()
    ac['label'] = ac['country'].map(COUNTRY_LABELS).fillna(ac['country'])
    ac.to_csv(os.path.join(args.out, 'actor_countries.csv'), index=False)
    # actor yearly
    acy = con.execute("""
      SELECT year(event_date) AS year, country, COUNT(DISTINCT GLOBALEVENTID) AS events
      FROM actor_slots GROUP BY 1,2
    """).df()
    acy.to_csv(os.path.join(args.out, 'actor_countries_yearly.csv'), index=False)
    # actor pairs
    pairs = con.execute("""
      SELECT Actor1CountryCode AS c1, Actor2CountryCode AS c2, COUNT(*) AS events
      FROM events WHERE Actor1CountryCode <> '' AND Actor2CountryCode <> ''
      GROUP BY 1,2 ORDER BY events DESC
    """).df()
    pairs.to_csv(os.path.join(args.out, 'actor_pairs.csv'), index=False)
    # actor names
    con.execute("""
      CREATE OR REPLACE TEMP TABLE actor_names AS
      SELECT GLOBALEVENTID, Actor1Name AS name FROM events WHERE Actor1Name <> ''
      UNION ALL
      SELECT GLOBALEVENTID, Actor2Name FROM events WHERE Actor2Name <> ''
    """)
    names = con.execute("""
      SELECT name, COUNT(DISTINCT GLOBALEVENTID) AS events FROM actor_names GROUP BY 1 ORDER BY events DESC LIMIT 200
    """).df()
    names.to_csv(os.path.join(args.out, 'actor_names.csv'), index=False)
    # source domains
    src = con.execute("""
      SELECT source_domain, COUNT(*) AS events, AVG(tone) AS avg_tone
      FROM events WHERE source_domain <> '' GROUP BY 1 ORDER BY events DESC
    """).df()
    src.to_csv(os.path.join(args.out, 'source_domains.csv'), index=False)
    # hk share of sources by year
    srcy = con.execute("""
      SELECT year(event_date) AS year,
             COUNT(*) FILTER (WHERE source_domain LIKE '%.hk') AS hk_domain_events,
             COUNT(*) AS events
      FROM events WHERE source_domain <> '' GROUP BY 1 ORDER BY 1
    """).df()
    srcy['hk_domain_share'] = srcy['hk_domain_events'] / srcy['events']
    srcy.to_csv(os.path.join(args.out, 'source_hk_share_yearly.csv'), index=False)
    # top days by event count and article-weighted
    days = con.execute("""
      SELECT event_date AS date, COUNT(*) AS events, SUM(n_articles) AS articles,
             AVG(tone) AS avg_tone
      FROM events GROUP BY 1
      ORDER BY events DESC LIMIT 50
    """).df()
    days.to_csv(os.path.join(args.out, 'top_days_by_events.csv'), index=False)
    days_a = con.execute("""
      SELECT event_date AS date, COUNT(*) AS events, SUM(n_articles) AS articles,
             AVG(tone) AS avg_tone
      FROM events GROUP BY 1
      ORDER BY articles DESC LIMIT 50
    """).df()
    days_a.to_csv(os.path.join(args.out, 'top_days_by_articles.csv'), index=False)
    # top event codes for top 20 event days
    top20 = days.head(20)['date'].tolist()
    dstr = ','.join("DATE '" + pd.Timestamp(d).strftime('%Y-%m-%d') + "'" for d in top20)
    topcodes = con.execute(f"""
      SELECT event_date AS date, EventRootCode AS code, COUNT(*) AS events
      FROM events WHERE event_date IN ({dstr}) AND EventRootCode <> ''
      GROUP BY 1,2 QUALIFY row_number() OVER (PARTITION BY event_date ORDER BY COUNT(*) DESC) <= 3
      ORDER BY date, events DESC
    """).df() if top20 else pd.DataFrame()
    topcodes['label'] = topcodes['code'].map(ROOT_LABELS).fillna(topcodes['code'])
    topcodes.to_csv(os.path.join(args.out, 'top_days_top_codes.csv'), index=False)
    # top actor countries for top days
    topactors = con.execute(f"""
      SELECT s.event_date AS date, s.country, COUNT(DISTINCT s.GLOBALEVENTID) AS events
      FROM actor_slots s WHERE s.event_date IN ({dstr})
      GROUP BY 1,2 QUALIFY row_number() OVER (PARTITION BY s.event_date ORDER BY COUNT(DISTINCT s.GLOBALEVENTID) DESC) <= 4
      ORDER BY date, events DESC
    """).df() if top20 else pd.DataFrame()
    if not topactors.empty:
        topactors['label'] = topactors['country'].map(COUNTRY_LABELS).fillna(topactors['country'])
    topactors.to_csv(os.path.join(args.out, 'top_days_top_actors.csv'), index=False)
    # locations within HK
    loc = con.execute("""
      SELECT ActionGeo_FullName AS location, ActionGeo_CountryCode AS country, COUNT(*) AS events,
             AVG(tone) AS avg_tone
      FROM events WHERE ActionGeo_CountryCode='HK' AND ActionGeo_FullName <> '' AND ActionGeo_FullName <> 'Hong Kong'
      GROUP BY 1,2 ORDER BY events DESC LIMIT 100
    """).df()
    loc.to_csv(os.path.join(args.out, 'hk_locations.csv'), index=False)
    # yearly top codes (aggregate first, select top per year in pandas)
    ytc = con.execute("""
      SELECT year(event_date) AS yr, EventRootCode AS code, COUNT(*) AS events
      FROM events WHERE EventRootCode <> ''
      GROUP BY 1,2
    """).df()
    if not ytc.empty:
        ytc = ytc.sort_values(['yr','events'], ascending=[True, False]).groupby('yr', as_index=False).head(1).reset_index(drop=True)
        ytc['label'] = ytc['code'].map(ROOT_LABELS).fillna(ytc['code'])
    ytc.to_csv(os.path.join(args.out, 'yearly_top_codes.csv'), index=False)
    # yearly top actor countries
    yta = con.execute("""
      SELECT year(event_date) AS yr, country, COUNT(DISTINCT GLOBALEVENTID) AS events
      FROM actor_slots GROUP BY 1,2
    """).df()
    if not yta.empty:
        yta = yta.sort_values(['yr','events'], ascending=[True, False]).groupby('yr', as_index=False).head(1).reset_index(drop=True)
        yta['label'] = yta['country'].map(COUNTRY_LABELS).fillna(yta['country'])
    yta.to_csv(os.path.join(args.out, 'yearly_top_actors.csv'), index=False)
    # top 10 source domains overall, and their share by year
    top10 = con.execute("""
      SELECT source_domain FROM events WHERE source_domain <> '' GROUP BY 1 ORDER BY COUNT(*) DESC LIMIT 10
    """).fetchall()
    top10_list = [x[0] for x in top10]
    if top10_list:
        vals = ','.join("'" + x.replace("'", "''") + "'" for x in top10_list)
        top10y = con.execute(f"""
          SELECT year(event_date) AS year,
                 COUNT(*) FILTER (WHERE source_domain IN ({vals})) AS top10_events,
                 COUNT(*) AS events
          FROM events WHERE source_domain <> '' GROUP BY 1 ORDER BY 1
        """).df()
        top10y['top10_share'] = top10y['top10_events'] / top10y['events']
    else:
        top10y = pd.DataFrame()
    top10y.to_csv(os.path.join(args.out, 'source_top10_share_yearly.csv'), index=False)
    pdf = pd.DataFrame({'source_domain': top10_list})
    pdf.to_csv(os.path.join(args.out, 'top10_source_domains.csv'), index=False)
    # lag distribution
    lag = con.execute("""
      SELECT date_diff('day', event_date, report_date) AS lag_days, COUNT(*) AS events
      FROM events GROUP BY 1 ORDER BY 1
    """).df()
    lag.to_csv(os.path.join(args.out, 'lag_distribution.csv'), index=False)
    # stats: read all stats files, or a combined CSV from a previous analysis
    if args.stats_csv:
        stats = pd.read_csv(args.stats_csv, dtype={'file_date': str})
    elif args.stats_dir:
        stats = con.execute(f"""
          SELECT * FROM read_csv('{os.path.join(args.stats_dir, '*.tsv')}', sep='\\t', header=false,
            names=['file_date','total_rows','hk_rows','bad_rows','day_total','day_HK','day_SN','day_TW','day_MC','day_CH','day_US','day_UK','zip_bytes','md5ok'],
            all_varchar=true, quote='', escape='')
        """).df()
    else:
        raise SystemExit('Provide --stats-dir or --stats-csv')
    for c in ['total_rows','hk_rows','bad_rows','day_total','day_HK','day_SN','day_TW','day_MC','day_CH','day_US','day_UK','zip_bytes','md5ok']:
        stats[c] = pd.to_numeric(stats[c], errors='coerce')
    stats['date'] = pd.to_datetime(stats['file_date'], format='%Y%m%d')
    stats = stats.drop_duplicates('file_date').sort_values('date')
    stats.to_csv(os.path.join(args.out, 'daily_stats.csv'), index=False)
    # coverage calendar
    cal = pd.DataFrame({'date': pd.date_range(args.start, args.end, freq='D')})
    cal = cal.merge(stats, on='date', how='left')
    cal['has_data'] = cal['file_date'].notna()
    cal['partial'] = False
    cal['coverage_fraction'] = cal['has_data'].astype(float)
    if args.gap_coverage and os.path.exists(args.gap_coverage):
        gc = pd.read_csv(args.gap_coverage, sep='\t', dtype={'date': str})
        gc['coverage_fraction'] = gc['chunks'] / gc['expected_chunks']
        gc['partial'] = gc['chunks'] < gc['expected_chunks']
        cm = gc.set_index('date')['coverage_fraction'].to_dict()
        cal['coverage_fraction'] = cal.apply(
            lambda r: cm.get(r['file_date'], r['coverage_fraction']) if pd.notna(r['file_date']) else 0.0, axis=1)
        cal['partial'] = cal['file_date'].astype(str).isin(set(gc.loc[gc['partial'], 'date']))
        gc.to_csv(os.path.join(args.out, 'gap_coverage.csv'), index=False)
    cal.to_csv(os.path.join(args.out, 'daily_calendar.csv'), index=False)
    cov = {
        'days': len(cal), 'days_with_data': int(cal['has_data'].sum()),
        'days_missing': int((~cal['has_data']).sum()),
        'days_partial': int(cal['partial'].sum()),
        'full_equivalent_days': float(cal['coverage_fraction'].sum()),
        'missing_dates': cal.loc[~cal['has_data'], 'date'].dt.strftime('%Y-%m-%d').tolist(),
        'partial_dates': cal.loc[cal['partial'], 'date'].dt.strftime('%Y-%m-%d').tolist(),
        'files': int(len(stats)), 'zip_bytes': int(stats['zip_bytes'].sum()),
        'md5_ok_counts': stats['md5ok'].value_counts().to_dict(),
        'bad_rows': int(stats['bad_rows'].sum()),
    }
    q['coverage'] = cov
    # attention monthly from stats: sums for shares, means for daily averages
    att = stats.set_index('date')[['day_HK','day_SN','day_TW','day_MC','day_total']].copy()
    agg = att.resample('MS').agg(['sum','mean'])
    agg.columns = ['_'.join(c) for c in agg.columns]
    attm = agg.reset_index()
    for r in ['HK','SN','TW','MC']:
        attm[r+'_share_per_1000'] = attm['day_'+r+'_sum'] / attm['day_total_sum'] * 1000
    attm.to_csv(os.path.join(args.out, 'attention_monthly.csv'), index=False)
    # event code quad labels
    q['quad_counts'] = dict(con.execute("SELECT quad, COUNT(*) FROM events GROUP BY 1 ORDER BY 1").fetchall())
    q['year_counts'] = dict(con.execute("SELECT year(event_date), COUNT(*) FROM events GROUP BY 1 ORDER BY 1").fetchall())
    q['tone_mean'] = con.execute("SELECT AVG(tone) FROM events").fetchone()[0]
    q['tone_median'] = con.execute("SELECT median(tone) FROM events").fetchone()[0]
    q['action_hk_share'] = con.execute("SELECT AVG(CASE WHEN action_geo_hk THEN 1 ELSE 0 END) FROM events").fetchone()[0]
    q['source_hk_share'] = con.execute("SELECT AVG(CASE WHEN source_domain LIKE '%.hk' THEN 1 ELSE 0 END) FROM events WHERE source_domain <> ''").fetchone()[0]
    q['top_sources'] = src.head(20).to_dict(orient='records')
    q['top_actor_countries'] = ac.head(20).to_dict(orient='records')
    q['top_codes'] = codes.head(20).to_dict(orient='records')
    q['top_days_by_events'] = days.head(15).to_dict(orient='records')
    q['gap_coverage'] = (pd.read_csv(args.gap_coverage, sep='\t').to_dict(orient='records') if args.gap_coverage and os.path.exists(args.gap_coverage) else [])
    with open(os.path.join(args.out, 'summary.json'), 'w') as f:
        json.dump(q, f, ensure_ascii=False, indent=2, default=str)
    print(json.dumps({k:q[k] for k in ['n_events','date_min','date_max','tone_mean','action_hk_share','source_hk_share']}, ensure_ascii=False, indent=2, default=str))
    print('coverage', json.dumps(cov, ensure_ascii=False, default=str)[:500])
    print('WROTE', args.out)

if __name__ == '__main__':
    main()
