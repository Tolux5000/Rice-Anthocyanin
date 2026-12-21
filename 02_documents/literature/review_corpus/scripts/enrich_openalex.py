"""Enrich corpus with OpenAlex: full abstracts (reconstructed), DOI, venue, OA links."""
import pandas as pd, re, json, time, os, urllib.request, urllib.parse, urllib.error

HDRS = {'User-Agent': 'corpus-builder/1.0 (mailto:research@example.com)'}

def inv_to_text(inv):
    if not inv: return None
    pos = {}
    for w, ps in inv.items():
        for p in ps: pos[p] = w
    return ' '.join(pos[i] for i in sorted(pos))

def get(url):
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=HDRS)
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503):
                time.sleep(3 * (attempt + 1)); continue
            return None
        except Exception:
            time.sleep(2)
    return None

df = pd.read_csv('corpus_final_pre_enrich.csv')
df['url'] = df['url'].fillna(''); df['pdf_links'] = df['pdf_links'].fillna('')

def extract_doi(row):
    for src in (row['url'], row['pdf_links']):
        m = re.search(r'(10\.\d{4,9}/[^\s"\'\]\}<>),;]+)', src)
        if m:
            return m.group(1).rstrip('.').lower()
    return None

df['doi'] = df.apply(extract_doi, axis=1)
print('with DOI:', df['doi'].notna().sum(), flush=True)

out = {}
if os.path.exists('openalex_records.json'):
    with open('openalex_records.json', encoding='utf-8') as f:
        out = json.load(f)
    print('resuming with', len(out), 'already resolved', flush=True)
n = len(df)
for i, (_, row) in enumerate(df.iterrows()):
    key = re.sub(r'[^a-z0-9]+', '', str(row['title']).lower())
    if key in out:
        continue
    rec = None
    if isinstance(row['doi'], str) and row['doi']:
        rec = get('https://api.openalex.org/works/https://doi.org/' + urllib.parse.quote(str(row['doi'])))
    if not rec:
        q = urllib.parse.quote(str(row['title'])[:200])
        resp = get(f'https://api.openalex.org/works?search={q}&per-page=1')
        if resp and resp.get('results'):
            cand = resp['results'][0]
            ck = re.sub(r'[^a-z0-9]+', '', (cand.get('title') or '').lower())
            # accept only close title matches
            if ck and (ck in key or key in ck or ck[:60] == key[:60]):
                rec = cand
    if rec:
        authors = '; '.join(a['author']['display_name'] for a in rec.get('authorships', [])[:8])
        src = (rec.get('primary_location') or {}).get('source') or {}
        pdf_url = None
        boa = rec.get('best_oa_location') or {}
        pdf_url = boa.get('pdf_url') or (rec.get('open_access') or {}).get('oa_url')
        out[key] = {
            'title_oa': rec.get('title'),
            'doi': (rec.get('doi') or '').replace('https://doi.org/', ''),
            'year_oa': rec.get('publication_year'),
            'venue': src.get('display_name'),
            'authors_oa': authors,
            'cited_by': rec.get('cited_by_count'),
            'is_oa': (rec.get('open_access') or {}).get('is_oa'),
            'oa_pdf': pdf_url,
            'abstract_full': inv_to_text(rec.get('abstract_inverted_index')),
            'type': rec.get('type'),
        }
    if i % 10 == 0:
        with open('openalex_records.json', 'w', encoding='utf-8') as f:
            json.dump(out, f, ensure_ascii=False)
        print(f'{i}/{n} resolved={len(out)} [saved]', flush=True)
    time.sleep(0.12)

with open('openalex_records.json', 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False)
print('DONE resolved:', len(out), 'of', n, flush=True)
