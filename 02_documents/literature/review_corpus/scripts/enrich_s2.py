"""Enrich corpus with Semantic Scholar: full abstracts, DOIs, OA PDF links."""
import pandas as pd, re, json, time, sys, urllib.request, urllib.parse, urllib.error

BASE = 'https://api.semanticscholar.org/graph/v1'
FIELDS = 'title,abstract,authors,year,venue,externalIds,citationCount,openAccessPdf,tldr,publicationTypes,journal'
HDRS = {'User-Agent': 'corpus-builder/1.0'}

def http_json(req):
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            return json.loads(r.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        if e.code == 429:
            print('rate limited, sleeping 20s', flush=True); time.sleep(20)
            try:
                with urllib.request.urlopen(req, timeout=40) as r:
                    return json.loads(r.read().decode('utf-8'))
            except Exception as e2:
                print('retry failed:', e2, flush=True); return None
        print('HTTP', e.code, flush=True); return None
    except Exception as e:
        print('ERR', e, flush=True); return None

df = pd.read_csv('corpus_final_pre_enrich.csv')
df['url'] = df['url'].fillna(''); df['pdf_links'] = df['pdf_links'].fillna('')

def extract_doi(row):
    for src in (row['url'], row['pdf_links']):
        m = re.search(r'(10\.\d{4,9}/[^\s"\'\]\}<>),;]+)', src)
        if m:
            d = m.group(1).rstrip('.')
            if 'doi/pdf' in src or 'doi/abs' in src or 'doi.org' in src or 'dx.doi' in src:
                return d
            # publisher URLs embedding doi path
            if re.search(r'10\.\d{4,9}/', src) and any(h in src for h in ['tandfonline','mdpi.com','springer.com','acs.org','wiley.com','sagepub','oup.com','frontiersin','nature.com','plos.org','biomedcentral','scirp','hindawi','ashs.org','spiedigitallibrary','opg.optica','osapublishing']):
                return d
    return None

df['doi'] = df.apply(extract_doi, axis=1)
print('with DOI:', df['doi'].notna().sum(), flush=True)

results = {}  # norm title -> s2 record
doi_ids = ['DOI:' + d for d in df['doi'].dropna().unique()]
for i in range(0, len(doi_ids), 100):
    chunk = doi_ids[i:i+100]
    body = json.dumps({'ids': chunk}).encode()
    req = urllib.request.Request(BASE + '/paper/batch?fields=' + FIELDS, data=body,
                                 headers={**HDRS, 'Content-Type': 'application/json'})
    resp = http_json(req)
    if resp:
        for rec in resp:
            if rec and rec.get('title'):
                key = re.sub(r'[^a-z0-9]+', '', rec['title'].lower())
                results[key] = rec
    print(f'batch {i//100+1}: resolved total {len(results)}', flush=True)
    time.sleep(2)

# title match for the rest
need = df[~df['title'].map(lambda t: re.sub(r'[^a-z0-9]+','',str(t).lower())).isin(results.keys())]
print('title-match needed:', len(need), flush=True)
for j, (_, row) in enumerate(need.iterrows()):
    q = urllib.parse.quote(str(row['title'])[:300])
    req = urllib.request.Request(f'{BASE}/paper/search/match?query={q}&fields={FIELDS}', headers=HDRS)
    resp = http_json(req)
    if resp and resp.get('data'):
        rec = resp['data'][0]
        if rec.get('title'):
            key = re.sub(r'[^a-z0-9]+', '', rec['title'].lower())
            results[key] = rec
    if j % 20 == 0:
        print(f'title-match {j}/{len(need)}, resolved {len(results)}', flush=True)
    time.sleep(1.1)

with open('s2_records.json', 'w', encoding='utf-8') as f:
    json.dump(results, f, ensure_ascii=False)
print('DONE total resolved:', len(results), flush=True)
