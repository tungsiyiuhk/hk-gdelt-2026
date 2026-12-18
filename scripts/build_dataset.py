#!/usr/bin/env python3
"""Build a clean Hong Kong-related GDELT event dataset from daily TSVs.

Usage: python build_dataset.py --daily DIR --stats DIR --out DIR
"""
import argparse, json, os, re, glob
import duckdb

COLS = """GLOBALEVENTID SQLDATE MonthYear Year FractionDate Actor1Code Actor1Name Actor1CountryCode Actor1KnownGroupCode Actor1EthnicCode Actor1Religion1Code Actor1Religion2Code Actor1Type1Code Actor1Type2Code Actor1Type3Code Actor2Code Actor2Name Actor2CountryCode Actor2KnownGroupCode Actor2EthnicCode Actor2Religion1Code Actor2Religion2Code Actor2Type1Code Actor2Type2Code Actor2Type3Code IsRootEvent EventCode EventBaseCode EventRootCode QuadClass GoldsteinScale NumMentions NumSources NumArticles AvgTone Actor1Geo_Type Actor1Geo_FullName Actor1Geo_CountryCode Actor1Geo_ADM1Code Actor1Geo_Lat Actor1Geo_Long Actor1Geo_FeatureID Actor2Geo_Type Actor2Geo_FullName Actor2Geo_CountryCode Actor2Geo_ADM1Code Actor2Geo_Lat Actor2Geo_Long Actor2Geo_FeatureID ActionGeo_Type ActionGeo_FullName ActionGeo_CountryCode ActionGeo_ADM1Code ActionGeo_Lat ActionGeo_Long ActionGeo_FeatureID DATEADDED SOURCEURL""".split()
COLS_SQL = ",".join(COLS)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--daily', required=True)
    ap.add_argument('--stats', required=True)
    ap.add_argument('--gap-coverage', default=None)
    ap.add_argument('--out', required=True)
    ap.add_argument('--start', default='20170101')
    ap.add_argument('--end', default='20261217')
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    con = duckdb.connect()
    # read all daily files, add file_date from filename
    con.execute(f"""
      CREATE OR REPLACE VIEW raw AS
      SELECT * EXCLUDE (filename),
             regexp_extract(filename, '([0-9]{{8}})[.]tsv$', 1) AS file_date
      FROM read_csv({json.dumps(os.path.join(args.daily, '*.tsv'))},
                    sep='\t', header=false, names={COLS!r}, filename=true,
                    all_varchar=true, quote='', escape='', ignore_errors=false)
    """)
    total_rows = con.execute("SELECT COUNT(*) FROM raw").fetchone()[0]
    unique_ids = con.execute("SELECT COUNT(DISTINCT GLOBALEVENTID) FROM raw").fetchone()[0]
    dup_rows = con.execute("SELECT COUNT(*) FROM (SELECT GLOBALEVENTID FROM raw GROUP BY 1 HAVING COUNT(*)>1)").fetchone()[0]
    # enriched view
    con.execute(f"""
      CREATE OR REPLACE VIEW enriched AS
      SELECT *,
        strptime(file_date, '%Y%m%d')::DATE AS report_date,
        strptime(SQLDATE, '%Y%m%d')::DATE AS event_date,
        lower(regexp_replace(regexp_extract(SOURCEURL, '^https?://([^/]+)', 1), '^www[.]', '')) AS source_domain,
        (ActionGeo_CountryCode = 'HK') AS action_geo_hk,
        (Actor1Geo_CountryCode = 'HK' OR Actor2Geo_CountryCode = 'HK') AS actor_geo_hk,
        (Actor1CountryCode = 'HKG' OR Actor2CountryCode = 'HKG') AS actor_country_hk,
        (strpos(lower(Actor1Name || ' ' || Actor2Name || ' ' || Actor1Geo_FullName || ' ' || Actor2Geo_FullName || ' ' || ActionGeo_FullName), 'hong kong') > 0
         OR strpos(lower(Actor1Name || ' ' || Actor2Name || ' ' || Actor1Geo_FullName || ' ' || Actor2Geo_FullName || ' ' || ActionGeo_FullName), 'hongkong') > 0) AS name_hk,
        TRY_CAST(AvgTone AS DOUBLE) AS tone,
        TRY_CAST(GoldsteinScale AS DOUBLE) AS goldstein,
        TRY_CAST(NumMentions AS BIGINT) AS n_mentions,
        TRY_CAST(NumSources AS BIGINT) AS n_sources,
        TRY_CAST(NumArticles AS BIGINT) AS n_articles,
        TRY_CAST(QuadClass AS INTEGER) AS quad,
        TRY_CAST(IsRootEvent AS INTEGER) AS is_root
      FROM raw
      WHERE SQLDATE >= '{args.start}' AND SQLDATE <= '{args.end}' AND GLOBALEVENTID IS NOT NULL AND GLOBALEVENTID <> ''
    """)
    # add hk_related
    con.execute("CREATE OR REPLACE VIEW enriched2 AS SELECT *, (action_geo_hk OR actor_geo_hk OR actor_country_hk OR name_hk) AS hk_related FROM enriched")
    in_range = con.execute("SELECT COUNT(*) FROM enriched").fetchone()[0]
    # duplicates within range
    dup_in_range = con.execute("SELECT COUNT(*) FROM (SELECT GLOBALEVENTID FROM enriched GROUP BY 1 HAVING COUNT(*)>1)").fetchone()[0]
    # dedupe keeping latest report_date, then highest articles
    con.execute("""
      CREATE OR REPLACE TABLE events AS
      SELECT * EXCLUDE (rn) FROM (
        SELECT *, ROW_NUMBER() OVER (PARTITION BY GLOBALEVENTID ORDER BY report_date DESC, TRY_CAST(NumArticles AS BIGINT) DESC NULLS LAST) AS rn
        FROM enriched2
      ) WHERE rn = 1
    """)
    n_events = con.execute("SELECT COUNT(*) FROM events").fetchone()[0]
    # write parquet
    out_parquet = os.path.join(args.out, 'hk_gdelt_events.parquet')
    con.execute(f"COPY events TO '{out_parquet}' (FORMAT PARQUET, COMPRESSION ZSTD)")
    # quality metrics
    q = {}
    q['files_daily'] = len(glob.glob(os.path.join(args.daily, '*.tsv')))
    q['raw_rows'] = total_rows
    q['raw_unique_ids'] = unique_ids
    q['raw_duplicate_ids'] = dup_rows
    q['rows_in_date_range'] = in_range
    q['duplicate_ids_in_range'] = dup_in_range
    q['events_after_dedupe'] = n_events
    q['date_min'] = con.execute("SELECT min(event_date) FROM events").fetchone()[0].isoformat()
    q['date_max'] = con.execute("SELECT max(event_date) FROM events").fetchone()[0].isoformat()
    q['report_date_min'] = con.execute("SELECT min(report_date) FROM events").fetchone()[0].isoformat()
    q['report_date_max'] = con.execute("SELECT max(report_date) FROM events").fetchone()[0].isoformat()
    q['flag_counts'] = {c: con.execute(f"SELECT COUNT(*) FROM events WHERE {c}").fetchone()[0]
                        for c in ['action_geo_hk','actor_geo_hk','actor_country_hk','name_hk','hk_related']}
    q['quad_counts'] = dict(con.execute("SELECT quad, COUNT(*) FROM events GROUP BY quad ORDER BY quad").fetchall())
    q['year_counts'] = dict(con.execute("SELECT year(event_date), COUNT(*) FROM events GROUP BY 1 ORDER BY 1").fetchall())
    q['completeness'] = {}
    for c in ['Actor1CountryCode','Actor2CountryCode','AvgTone','SOURCEURL','EventRootCode','ActionGeo_CountryCode','ActionGeo_FullName','NumArticles']:
        q['completeness'][c] = con.execute(f"SELECT AVG(CASE WHEN {c} IS NOT NULL AND {c} <> '' THEN 1 ELSE 0 END) FROM events").fetchone()[0]
    # lag percentiles
    q['lag_days'] = con.execute("""
      SELECT quantile_cont(date_diff('day', event_date, report_date), [0.05,0.25,0.5,0.75,0.95,0.99]) FROM events
    """).fetchone()[0]
    # source domains
    q['source_domains_top'] = con.execute("SELECT source_domain, COUNT(*) c FROM events WHERE source_domain <> '' GROUP BY 1 ORDER BY c DESC LIMIT 20").fetchall()
    q['source_domains_n'] = con.execute("SELECT COUNT(DISTINCT source_domain) FROM events WHERE source_domain <> ''").fetchone()[0]
    # Write quality json
    with open(os.path.join(args.out, 'quality.json'), 'w') as f:
        json.dump(q, f, ensure_ascii=False, indent=2, default=str)
    print(json.dumps({k:q[k] for k in ['files_daily','raw_rows','raw_unique_ids','rows_in_date_range','duplicate_ids_in_range','events_after_dedupe','date_min','date_max','flag_counts']}, ensure_ascii=False, indent=2))
    print('wrote', out_parquet)
    con.close()

if __name__ == '__main__':
    main()
