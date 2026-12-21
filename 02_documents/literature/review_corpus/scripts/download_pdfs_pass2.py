"""Second-pass PDF retrieval: Unpaywall for known DOIs + direct-pdf URL patterns
for MDPI/Frontiers/PMC. Only processes papers that still lack a local PDF."""
import pandas as pd, re, os, time, urllib.request, urllib.error, json

HDRS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) corpus-builder'}
OUT = 'pdfs'
df = pd.read_csv('corpus_master.csv').fillna('')

def unpaywall(doi):
    try:
        url = f'https://api.unpaywall.org/v2/{doi}?email=corpus.builder@proton.me'
        req = urllib.request.Request(url, headers=HDRS)
        with urllib.request.urlopen(req, timeout=20) as r:
            d = json.loads(r.read().decode())
        loc = d.get('best_oa_location') or {}
        if loc.get('url_for_pdf'):
            return loc['url_for_pdf']
        for l in d.get('oa_locations', []):
            if l.get('url_for_pdf'):
                return l['url_for_pdf']
    except Exception:
        return None
    return None

def try_download(url, path):
    try:
        req = urllib.request.Request(url, headers=HDRS)
        with urllib.request.urlopen(req, timeout=25) as r:
            data = r.read(45_000_000)
        if data[:5] != b'%PDF-':
            return 'not-pdf'
        with open(path, 'wb') as f:
            f.write(data)
        return 'ok'
    except Exception as e:
        return f'fail:{type(e).__name__}'

def candidates(r):
    c = []
    doi = r['doi_final']
    if doi:
        up = unpaywall(doi)
        if up: c.append(up)
        c.append('https://doi.org/' + doi)
    for u in re.findall(r'https?://[^\s\'\]\)]+', r['url'] + ' ' + r['pdf_links']):
        if 'mdpi.com' in u:
            base = u.split('/pdf')[0].rstrip('/')
            c += [base + '/pdf', base + '/pdf?version=1']
        elif 'frontiersin.org' in u:
            base = u.split('/full')[0].rstrip('/')
            c += [base + '/pdf']
        elif 'pmc.ncbi.nlm.nih.gov' in u:
            m = re.search(r'(PMC\d+)', u)
            if m:
                pmc = m.group(1)
                c += [f'https://europepmc.org/articles/{pmc}?pdf=render',
                      f'https://pmc.ncbi.nlm.nih.gov/articles/{pmc}/pdf/']
        elif 'sciencedirect.com' in u and 'pii' in u:
            c.append(u.replace('/abs/', '/') + '/pdfft')
    seen, out = set(), []
    for x in c:
        if x and x not in seen:
            seen.add(x); out.append(x)
    return out[:4]

n_ok = 0
todo = df[df['pdf_file'].astype(str).str.len() < 3]
print('second pass candidates:', len(todo), flush=True)
for i, (_, r) in enumerate(todo.iterrows()):
    path = os.path.join(OUT, f"{r['paper_id']}_" + (re.sub(r'[^A-Za-z]', '', str(r['authors']).split(',')[0].split(';')[0].strip().split(' ')[0]) or 'anon') + f"{int(r['year']) if str(r['year']) else 0}.pdf")
    got = 'none'
    for u in candidates(r):
        got = try_download(u, path)
        if got == 'ok':
            df.loc[df['paper_id'] == r['paper_id'], 'pdf_file'] = os.path.basename(path)
            n_ok += 1
            print('OK', r['paper_id'], flush=True)
            break
        time.sleep(0.3)
    if i % 20 == 0:
        print(f'{i}/{len(todo)} new_ok={n_ok}', flush=True)
    time.sleep(0.4)

df.to_csv('corpus_master.csv', index=False)
total = (df['pdf_file'].astype(str).str.len() > 3).sum()
print(f'DONE second pass added {n_ok}; total PDFs {total}/{len(df)}', flush=True)
