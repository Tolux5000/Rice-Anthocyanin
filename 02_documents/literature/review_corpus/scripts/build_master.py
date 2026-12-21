"""Merge scholar corpus with OpenAlex enrichment -> corpus_master.csv + corpus.bib
Papers are numbered by review section (axis), then by score within section."""
import pandas as pd, re, json, math

df = pd.read_csv('corpus_final_pre_enrich.csv')
df['abstract'] = df['abstract'].fillna('')
for c in ['url', 'pdf_links', 'authors', 'publication_info', 'title']:
    df[c] = df[c].fillna('')
df['norm'] = df['title'].map(lambda t: re.sub(r'[^a-z0-9]+', '', str(t).lower()))

with open('openalex_records.json', encoding='utf-8') as f:
    oa = json.load(f)

def oa_get(row, field):
    rec = oa.get(row['norm'])
    return rec.get(field) if rec else None

def extract_doi(row):
    for src in (str(row['url']), str(row['pdf_links'])):
        m = re.search(r'(10\.\d{4,9}/[^\s"\'\]\}<>),;]+)', src)
        if m:
            return m.group(1).rstrip('.').lower()
    return ''
df['doi'] = df.apply(extract_doi, axis=1)
df['doi_final'] = df.apply(lambda r: oa_get(r, 'doi') or r['doi'], axis=1)
df['abstract_full'] = df.apply(lambda r: oa_get(r, 'abstract_full') or '', axis=1)
df['venue_oa'] = df.apply(lambda r: oa_get(r, 'venue') or '', axis=1)
df['cited_by_oa'] = df.apply(lambda r: oa_get(r, 'cited_by'), axis=1)
df['oa_pdf'] = df.apply(lambda r: oa_get(r, 'oa_pdf') or '', axis=1)
df['is_oa'] = df.apply(lambda r: oa_get(r, 'is_oa'), axis=1)
df['oa_type'] = df.apply(lambda r: oa_get(r, 'type') or '', axis=1)
df['resolved'] = df['norm'].isin(oa.keys())

# recompute axis tags on richer text (title + full abstract where available)
axes = {
 'A_grain_spec': [r'single.?kernel', r'single.?grain', r'single.?seed', r'\bcereal', r'\bwheat\b', r'\bmaize\b', r'\bcorn\b', r'\brice\b', r'\bbarley\b', r'\bsorghum\b', r'\bkernels?\b', r'\bgrain', r'\bseed'],
 'B_spatial': [r'spatially.?resolved', r'spatial.?frequency', r'structured.?illumination', r'backscatter', r'diffuse reflectance profile', r'depth.?resolved', r'laser.light scattering'],
 'C_optprops': [r'optical propert', r'absorption coefficient', r'reduced scattering', r'scattering coefficient', r'anisotropy', r'monte carlo', r'adding.?doubling', r'diffusion (approximation|theory|model|equation)', r'inverse (model|problem|algorithm)', r'radiative transfer', r'integrating sphere', r'time.?resolved spectroscopy', r'turbid'],
 'D_pigment': [r'anthocyanin', r'pigment', r'black rice', r'pigmented rice', r'cyanidin', r'chlorophyll', r'carotenoid', r'color'],
 'E_methods': [r'chemometric', r'partial least', r'\bpls\b', r'deep learning', r'neural network', r'\bsvm\b', r'variable selection', r'calibration', r'hyperspectral', r'near.?infrared', r'\bnir\b', r'spectroscop'],
 'F_review': [r'\breview\b'],
}
df['text'] = (df['title'] + ' ' + df['abstract_full'].fillna('') + ' ' + df['abstract']).str.lower()
for ax, pats in axes.items():
    df[ax] = df['text'].apply(lambda t: sum(1 for p in pats if re.search(p, t)))

# primary axis assignment (priority: pigment+grain -> D; spatial/opts -> B/C; grain -> A; methods -> E; review flag kept separate)
def primary_axis(r):
    if r['D_pigment'] >= 2 and r['A_grain_spec'] >= 1: return 'D'
    if r['B_spatial'] >= 1: return 'B'
    if r['C_optprops'] >= 2: return 'C'
    if r['A_grain_spec'] >= 2: return 'A'
    if r['D_pigment'] >= 1: return 'D'
    if r['C_optprops'] >= 1: return 'C'
    if r['E_methods'] >= 1: return 'E'
    return 'E'
df['axis'] = df.apply(primary_axis, axis=1)
df['is_review'] = df['F_review'] > 0

df['cit'] = pd.to_numeric(df['citations'], errors='coerce').fillna(0)
df.loc[df['cited_by_oa'].notna(), 'cit'] = df.loc[df['cited_by_oa'].notna(), 'cited_by_oa'].astype(float)
df['score_kw'] = 3*df['A_grain_spec'] + 3*df['B_spatial'] + 3*df['C_optprops'] + 2*df['D_pigment'] + df['E_methods'] + df['F_review']
df['score'] = df['score_kw'] + 2.5*df['cit'].apply(lambda c: math.log10(float(c)+1))

axis_order = {'A': 0, 'B': 1, 'C': 2, 'D': 3, 'E': 4}
df = df.sort_values(['axis', 'score'], key=lambda s: s.map(axis_order) if s.name == 'axis' else s, ascending=[True, False])
df = df.reset_index(drop=True)
df['paper_id'] = ['P%03d' % (i+1) for i in range(len(df))]

keep = ['paper_id','title','authors','year','cit','venue_oa','publication_info','doi_final','url','oa_pdf','is_oa','abstract_full','abstract','axis','is_review','resolved','source_query','pdf_links']
df[keep].to_csv('corpus_master.csv', index=False)
print('master rows:', len(df))
print('resolved with full abstract:', (df['abstract_full'].fillna('').str.len() > 100).sum())
print('with OA pdf url:', (df['oa_pdf'].fillna('').str.len() > 5).sum())
print(df['axis'].value_counts().sort_index())

# BibTeX
def bibkey(r):
    first = re.sub(r'[^A-Za-z]', '', str(r['authors']).split(',')[0].split(';')[0].split(' ')[0]) or 'anon'
    yr = int(r['year']) if pd.notna(r['year']) else 0
    return f'{first}{yr}' + re.sub(r'[^A-Za-z]', '', str(r['title']).split(' ')[0])[:12]

lines = []
for _, r in df.iterrows():
    venue = r['venue_oa'] or re.sub(r'.*-\s*', '', str(r['publication_info'])).strip()
    yr = int(r['year']) if pd.notna(r['year']) else ''
    entry = f"@article{{{bibkey(r)},\n  title = {{{r['title']}}},\n  author = {{{str(r['authors']).replace(';', ' and')}}},\n  year = {{{yr}}},\n  journal = {{{venue}}},"
    if r['doi_final']:
        entry += f"\n  doi = {{{r['doi_final']}}},"
    if r['url']:
        entry += f"\n  url = {{{r['url']}}},"
    entry += f"\n  keywords = {{axis_{r['axis']}}}\n}}\n"
    lines.append(entry)
with open('corpus.bib', 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))
print('corpus.bib written:', len(lines), 'entries')
