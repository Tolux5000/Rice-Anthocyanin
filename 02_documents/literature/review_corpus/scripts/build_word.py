"""Build the one-page-per-paper summary Word document from corpus_master.csv."""
import pandas as pd, re, datetime
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

df = pd.read_csv('corpus_master.csv').fillna('')

AXES = {
 'A': ('Section A — Single-kernel & cereal-grain spectroscopy applications (chemometric status quo)',
       'Role in the review: evidence for the chemometric status quo chapter — what single-kernel/bulk NIR and HSI already achieve, and where empirical calibrations break (variety, year, geometry, saturation).'),
 'B': ('Section B — Spatially resolved / depth-resolved spectroscopy techniques',
       'Role in the review: core technique literature for the spatially resolved chapter — source-detector separation, diffusion profiles, SFDI/SIRI, backscattering — the measurement family this project extends to small layered kernels.'),
 'C': ('Section C — Optical properties (μa, μs′, g, n) and inversion methods',
       'Role in the review: methods backbone — light-transport theory (RTE, diffusion approximation, Monte Carlo), measurement (integrating sphere/IAD, SRS, TRS), and inverse estimation of optical properties in turbid media.'),
 'D': ('Section D — Pigments, anthocyanins and pigmented rice',
       'Role in the review: the pigment chapter — anthocyanin chemistry, reference quantification (pH-differential, HPLC), and non-destructive pigment sensing; anchors the black-rice case study.'),
 'E': ('Section E — Chemometrics, machine learning and spectral methods',
       'Role in the review: methods survey material — preprocessing, variable selection, regression/classification, deep learning — the data-driven counterpart contrasted with physics-constrained inversion.'),
}

CROPS = ['rice', 'wheat', 'maize', 'corn', 'barley', 'sorghum', 'oat', 'soybean', 'peanut', 'apple', 'mango', 'peach', 'pear', 'tomato', 'potato', 'kiwifruit', 'grape', 'banana', 'milk', 'cheese', 'meat', 'pork', 'beef', 'fish', 'seed']
TRAITS = ['protein', 'moisture', 'starch', 'amylose', 'oil', 'fat', 'hardness', 'vitreousness', 'deoxynivalenol', 'aflatoxin', 'fumonisin', 'mycotoxin', 'vigor', 'germination', 'firmness', 'soluble solids', 'anthocyanin', 'chlorophyll', 'carotenoid', 'water', 'sugar', 'density', 'waxy', 'sprout', 'fungal', 'insect', 'damage', 'mildew', 'bruise']
METHODS = ['PLSR', 'partial least squares', 'PLS-DA', 'SVM', 'support vector', 'neural network', 'CNN', 'deep learning', 'random forest', 'LDA', 'PCA', 'Monte Carlo', 'diffusion', 'adding-doubling', 'integrating sphere', 'hyperspectral', 'multispectral', 'NIR', 'near-infrared', 'visible', 'Raman', 'calibration transfer', 'variable selection', 'SNV', 'MSC']

def detect(text, vocab):
    t = ' ' + text.lower() + ' '
    found = []
    for w in vocab:
        if re.search(r'(?<![a-z])' + re.escape(w.lower()) + r's?(?![a-z])', t):
            found.append(w)
    return found

def clean_abs(a):
    a = re.sub(r'\s+', ' ', a).strip()
    return a

def split_sentences(a):
    parts = re.split(r'(?<=[.!?])\s+(?=[A-Z0-9(])', a)
    return [p.strip() for p in parts if len(p.strip()) > 20]

def pick_findings(sents):
    kw = re.compile(r'(result|showed|achieved|accuracy|r\s?2|rmse|rpd|%|demonstrated|found that|indicat|outperform|correlat|error)', re.I)
    return [s for s in sents if kw.search(s)][:3]

doc = Document()

# base styles
st = doc.styles['Normal']
st.font.name = 'Calibri'; st.font.size = Pt(10)
st.element.rPr.rFonts.set(qn('w:eastAsia'), 'SimSun')
for s in doc.sections:
    s.top_margin = Cm(2); s.bottom_margin = Cm(2); s.left_margin = Cm(2.2); s.right_margin = Cm(2.2)

# footer page number
def add_page_numbers():
    for section in doc.sections:
        p = section.footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        for el, txt in (('begin', None), (None, 'PAGE'), ('end', None)):
            if el:
                f = OxmlElement('w:fldChar'); f.set(qn('w:fldCharType'), el); run._r.append(f)
            else:
                i = OxmlElement('w:instrText'); i.set(qn('xml:space'), 'preserve'); i.text = ' PAGE '; run._r.append(i)

def hrule(p):
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement('w:pBdr'); bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single'); bottom.set(qn('w:sz'), '6'); bottom.set(qn('w:space'), '1'); bottom.set(qn('w:color'), '888888')
    pbdr.append(bottom); pPr.append(pbdr)

# ---------- cover ----------
t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run('\n\nReview Corpus — Paper Summaries\n'); r.font.size = Pt(24); r.font.bold = True
t2 = doc.add_paragraph(); t2.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t2.add_run('Physics-constrained spectroscopy of cereal grains at the single-kernel scale\n(review project: spatially resolved diffuse reflectance, rice kernel anthocyanin)'); r.font.size = Pt(13)
t3 = doc.add_paragraph(); t3.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t3.add_run(f'\nCompiled 1–2 December 2026 · {len(df)} papers\nRice_Kernel_Spectroscopy_Project / 02_documents / literature / review_corpus'); r.font.size = Pt(11)

p = doc.add_paragraph()
p.add_run('\nHow this document was built. ').bold = True
p.add_run('The corpus was assembled by systematic keyword search (Google Scholar index via the scholar plugin, 20 query axes, 1,000 raw records), deduplicated to 911 unique titles, scored for relevance against six review axes, and cut to the top papers plus manually anchored seminal references. Metadata and abstracts were enriched from OpenAlex. Each paper occupies one page: bibliographic record, a structured summary (objective / approach / key findings, extracted from the indexed abstract), and an analyst note on its role in the review. Where no abstract is indexed, the page says so explicitly rather than guessing content. Open-access PDFs were downloaded where a legal public link exists; paywalled papers are listed with DOI/URL only.')
p = doc.add_paragraph()
p.add_run('Caveats. ').bold = True
p.add_run('Summaries are abstract-based extractive summaries, not full-text critical appraisals. Citation counts come from Google Scholar / OpenAlex and differ by database. Verify any number before quoting it in the manuscript.')

# corpus stats
stats = doc.add_paragraph()
n_pdf = (df['pdf_file'].astype(str).str.len() > 3).sum() if 'pdf_file' in df else 0
stats.add_run(f'\nCorpus statistics: ').bold = True
stats.add_run(f'{len(df)} papers; {int((df["abstract_full"].astype(str).str.len() > 100).sum())} with full indexed abstract; {n_pdf} open-access PDFs stored in pdfs/. Sections: '
              + ', '.join(f'{k}: {(df["axis"] == k).sum()}' for k in 'ABCDE') + '.')

# ---------- index ----------
doc.add_page_break()
doc.add_heading('Corpus index', level=1)
for k in 'ABCDE':
    h = doc.add_heading(AXES[k][0], level=2)
    sub = df[df['axis'] == k]
    for _, r in sub.iterrows():
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        yr = int(r['year']) if str(r['year']) not in ('', 'nan') else 'n.d.'
        run = p.add_run(f"{r['paper_id']}  ")
        run.font.bold = True; run.font.size = Pt(8.5)
        run2 = p.add_run(f"{r['title']} ({yr})")
        run2.font.size = Pt(8.5)

# ---------- paper pages ----------
for k in 'ABCDE':
    doc.add_page_break()
    doc.add_heading(AXES[k][0], level=1)
    d = doc.add_paragraph(AXES[k][1]); d.runs[0].font.italic = True; d.runs[0].font.size = Pt(9.5)

    sub = df[df['axis'] == k]
    for idx, (_, r) in enumerate(sub.iterrows()):
        doc.add_page_break()
        yr = int(r['year']) if str(r['year']) not in ('', 'nan') else 'n.d.'
        doc.add_heading(f"[{r['paper_id']}] {r['title']}", level=2)

        # bibliographic record
        p = doc.add_paragraph(); hrule(p)
        venue = r['venue_oa'] or re.sub(r'.*-\s*', '', str(r['publication_info'])).strip()
        cite = int(r['cit']) if str(r['cit']) not in ('', 'nan') else 0
        authors = str(r['authors']).replace(';', ',')
        meta = p.add_run(f"{authors} ({yr}). {venue}. Citations: {cite}.")
        meta.font.size = Pt(9); meta.font.color.rgb = RGBColor(0x44, 0x44, 0x44)
        p2 = doc.add_paragraph()
        link = ('DOI: ' + r['doi_final']) if r['doi_final'] else str(r['url'])
        pdfnote = f"PDF: pdfs/{r['pdf_file']}" if str(r.get('pdf_file', '')) else 'PDF: not open access / not retrieved — use DOI link'
        m2 = p2.add_run(f"{link}\n{pdfnote}")
        m2.font.size = Pt(8.5); m2.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

        abs_text = clean_abs(r['abstract_full']) if str(r['abstract_full']).strip() else clean_abs(r['abstract'])
        text_for_detect = (r['title'] + ' ' + abs_text).lower()
        crops = detect(text_for_detect, CROPS); traits = detect(text_for_detect, TRAITS); methods = detect(text_for_detect, METHODS)

        if abs_text and len(abs_text) > 80 and '…' not in abs_text[:40]:
            sents = split_sentences(abs_text)
            doc.add_heading('Summary', level=3)
            if sents:
                p = doc.add_paragraph(); p.add_run('Objective. ').bold = True
                p.add_run(sents[0]); p.paragraph_format.space_after = Pt(4)
                findings = pick_findings(sents[1:])
                middle = [s for s in sents[1:] if s not in findings]
                if middle:
                    p = doc.add_paragraph(); p.add_run('Approach. ').bold = True
                    p.add_run(' '.join(middle[:2])); p.paragraph_format.space_after = Pt(4)
                if findings:
                    p = doc.add_paragraph(); p.add_run('Key findings. ').bold = True
                    p.add_run(' '.join(findings)); p.paragraph_format.space_after = Pt(4)
            doc.add_heading('Abstract (indexed source)', level=3)
            pa = doc.add_paragraph(abs_text); pa.runs[0].font.size = Pt(8.5); pa.runs[0].font.color.rgb = RGBColor(0x55, 0x55, 0x55)
        elif abs_text:
            doc.add_heading('Summary', level=3)
            p = doc.add_paragraph()
            p.add_run('Only a truncated abstract snippet is indexed for this paper; verbatim snippet: ').bold = True
            p.add_run(abs_text)
        else:
            doc.add_heading('Summary', level=3)
            p = doc.add_paragraph()
            p.add_run('No abstract is indexed for this paper in Google Scholar or OpenAlex. ').bold = True
            p.add_run('This page records the verified bibliographic entry only; retrieve the full text via the DOI link above before citing.')

        # analyst note
        doc.add_heading('Analyst note — role in the review', level=3)
        note = doc.add_paragraph()
        ents = []
        if crops: ents.append('Crops/materials: ' + ', '.join(crops[:6]))
        if traits: ents.append('Traits/analytes: ' + ', '.join(dict.fromkeys(traits))[:150])
        if methods: ents.append('Methods: ' + ', '.join(dict.fromkeys(methods))[:150])
        if ents:
            note.add_run(' | '.join(ents) + '\n').font.size = Pt(9)
        note.add_run(AXES[k][1] + (' Flagged as a review article — use for framing, not primary data.' if str(r['is_review']) == 'True' else '')).font.size = Pt(9)

add_page_numbers()
out = 'Review_Corpus_Paper_Summaries_2026-12-02.docx'
doc.save(out)
print('saved', out)
