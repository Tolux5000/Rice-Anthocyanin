"""Download open-access PDFs for the corpus. Tries OpenAlex OA url, then scholar pdf_links."""
import pandas as pd, re, os, time, urllib.request, urllib.error

HDRS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) corpus-builder'}
OUT = 'pdfs'
os.makedirs(OUT, exist_ok=True)

df = pd.read_csv('corpus_master.csv')
df['oa_pdf'] = df['oa_pdf'].fillna('')
df['pdf_links'] = df['pdf_links'].fillna('')

def scholar_links(s):
    return re.findall(r'https?://[^\s\'\]\)]+', s)

def safe_name(r):
    first = re.sub(r'[^A-Za-z]', '', str(r['authors']).split(',')[0].split(';')[0].strip().split(' ')[0]) or 'anon'
    yr = int(r['year']) if pd.notna(r['year']) else 0
    return f"{r['paper_id']}_{first}{yr}.pdf"

def try_download(url, path):
    try:
        req = urllib.request.Request(url, headers=HDRS)
        with urllib.request.urlopen(req, timeout=20) as r:
            ct = r.headers.get('Content-Type', '')
            data = r.read(45_000_000)
        if data[:5] != b'%PDF-':
            return 'not-pdf'
        with open(path, 'wb') as f:
            f.write(data)
        return 'ok'
    except Exception as e:
        return f'fail:{type(e).__name__}'

status = {}
for _, r in df.iterrows():
    path = os.path.join(OUT, safe_name(r))
    if os.path.exists(path) and os.path.getsize(path) > 20000:
        status[r['paper_id']] = 'exists'; continue
    urls = ([r['oa_pdf']] if r['oa_pdf'] else []) + scholar_links(r['pdf_links'])
    got = 'no-url'
    for u in urls:
        if not u or not u.startswith('http'): continue
        got = try_download(u, path)
        if got == 'ok': break
        time.sleep(0.3)
    status[r['paper_id']] = got
    if got == 'ok':
        print(f"OK  {r['paper_id']}", flush=True)
    time.sleep(0.4)

df['pdf_file'] = df['paper_id'].map(lambda p: safe_name(df[df['paper_id'] == p].iloc[0]) if status.get(p) in ('ok', 'exists') else '')
df['pdf_status'] = df['paper_id'].map(status)
df.to_csv('corpus_master.csv', index=False)
ok = sum(1 for v in status.values() if v in ('ok', 'exists'))
print(f'DONE downloaded/existing: {ok} of {len(df)}', flush=True)
from collections import Counter
print(Counter(v.split(':')[0] for v in status.values()), flush=True)
