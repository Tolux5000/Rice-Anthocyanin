# Review corpus — physics-constrained spectroscopy of cereal grains at single-kernel scale

Compiled 1–2 December 2026. Working folder for the planned review paper
("From chemometrics to light-transport physics: spectroscopic assessment of
cereal grain quality at the single-kernel scale").

## Contents

| Item | Description |
|---|---|
| `corpus_master.csv` | Master metadata table: 237 papers, numbered P001–P237, ordered by review section |
| `corpus.bib` | BibTeX for all 237 entries (axis keyword included per entry) |
| `Review_Corpus_Paper_Summaries_2026-12-02.docx` | One page per paper: record, structured summary, analyst note |
| `pdfs/` | 37 open-access PDFs (81 MB) downloaded from legal public links |
| `search_csv/` | Raw Google Scholar search results (20 queries, 1,000 records) + dedup files |
| `scripts/` | Reproducible pipeline: enrich_openalex.py, build_master.py, download_pdfs.py, download_pdfs_pass2.py, build_word.py |

## Method (short)

1. 20 keyword queries across six axes (see below), 50 results each, Google
   Scholar index via the scholar plugin → 1,000 raw records.
2. Deduplication by normalized title → 911 unique papers.
3. Relevance scoring: keyword groups weighted by axis + log citation count;
   top 230 retained, plus 7 manually anchored seminal references (Pope & Fry,
   Smith & Baker, Segelstein, Lee & Wrolstad, Abdel-Aal, Mollazade, Xia) → 237.
4. Metadata/abstract enrichment via OpenAlex (DOI resolution + title match);
   the API throttled heavily, so 42 papers have full abstracts and the rest
   use the indexed Google Scholar abstract snippets (marked per page).
5. Open-access PDFs: two download passes (direct links, then Unpaywall +
   MDPI/Frontiers/PMC direct-pdf patterns) → 37 PDFs. Paywalled papers are
   listed with DOI/URL only; 77 papers have resolved DOIs and all 237 have
   at least one source URL.

## Sections (axes)

- **A** (100 papers) — Single-kernel & cereal-grain spectroscopy applications (chemometric status quo)
- **B** (40) — Spatially resolved / depth-resolved spectroscopy techniques
- **C** (53) — Optical properties (μa, μs′, g, n) and inversion methods (RTE, diffusion, Monte Carlo, IAD)
- **D** (39) — Pigments, anthocyanins and pigmented rice
- **E** (5) — Pure chemometrics/ML methods (most methods papers study grains and are filed in A)

11 papers are flagged as review articles — useful for framing, not primary data.

## Caveats

- Summaries in the Word file are abstract-based extractive summaries, not
  full-text critical appraisals.
- Citation counts are Google Scholar / OpenAlex values and differ by database.
- Paywalled papers have no local PDF; use the DOI link.
- Verify any number before quoting it in the manuscript.
