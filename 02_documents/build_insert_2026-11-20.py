"""Build the band-saturation insert document (python-docx route; Node unavailable on this machine).
2026-11-20. Sources cited inline in brackets (python-docx has no footnote API)."""
import shutil, os
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = r"C:\Users\Tolux\Desktop\Rice_Kernel_Spectroscopy_Project\04_calculations\rho_profiles_litprops_2026-11-20.png"
OUT = os.path.join(HERE, "Insert_Band_Saturation_Wavelength_Strategy_2026-11-20.docx")

DARK = RGBColor(0x26, 0x32, 0x38)
PRIMARY = RGBColor(0x37, 0x47, 0x4F)
LIGHT = RGBColor(0x78, 0x90, 0x9C)

doc = Document()

def set_font(style_or_run, size=None, eastasia="SimSun"):
    f = style_or_run.font
    f.name = "Times New Roman"
    if size:
        f.size = Pt(size)
    rpr = f.element.get_or_add_rPr()
    rpr.rFonts.set(qn("w:eastAsia"), eastasia)

set_font(doc.styles["Normal"], 12)
for s in ("Heading 1", "Heading 2"):
    set_font(doc.styles[s])

def para(text, size=12, bold=False, italic=False, color=None, align=None, style=None):
    p = doc.add_paragraph(style=style)
    r = p.add_run(text)
    r.bold, r.italic = bold, italic
    r.font.size = Pt(size)
    if color:
        r.font.color.rgb = color
    if align:
        p.alignment = align
    p.paragraph_format.first_line_indent = Inches(0.33) if style is None and not bold else None
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.line_spacing = 1.25
    set_font(r, size)
    return p

# Title
para("Insert: Anthocyanin band saturation and measurement-wavelength strategy",
     size=17, bold=True, color=DARK, align=WD_ALIGN_PARAGRAPH.CENTER)
para("Draft insert for the research proposal / rig design spec — 20 Nov 2026. Based on the first Monte Carlo run with "
     "literature-anchored optical properties (04_calculations/kernel_mcx_litprops_2026-11-20.py).",
     size=10, italic=True, color=LIGHT, align=WD_ALIGN_PARAGRAPH.CENTER)

para("1. Finding: the anthocyanin band saturates at realistic pigment levels",
     size=14, bold=True, color=DARK, style="Heading 1")
para("Anchoring the kernel Monte Carlo model to the published cyanidin-3-glucoside (C3G) molar extinction coefficient "
     "(26,900 L mol\u207b\u00b9 cm\u207b\u00b9 at the band peak [Lee et al., J. AOAC Int. collaborative study; Giusti & "
     "Wrolstad 2001]) and to measured black-rice anthocyanin contents (12\u201351 mg C3G-equivalents per g bran dry "
     "weight [Zhang et al. 2010, J. Agric. Food Chem.]) gives a peak absorption coefficient of the pigmented "
     "pericarp\u2013aleurone layer of 17.9 mm\u207b\u00b9 per (mg/g). At a mid-range content of 3 mg/g, the model kernel "
     "is essentially optically black at 530 nm: the total escaping fraction falls from 0.92 (unpigmented) to 0.0013, "
     "and the collected reflectance at the shortest source\u2013collector separation (\u03c1 = 0.25 mm) is about "
     "5\u00d710\u207b\u2074 per launched photon. At 33 mg/g it falls to about 4\u00d710\u207b\u2075, below any "
     "realistic noise floor of the ASD-based rig.")
para("The saturation conclusion is robust: it follows from the extinction coefficient and the pigment concentrations, "
     "not from the still-uncertain scattering parameters. The in-vivo extinction can differ from the pH-1 solution "
     "value (pH, copigmentation, self-association), so the exact crossover concentrations carry a factor-of-a-few "
     "uncertainty; the qualitative effect does not. It is consistent with the visual appearance of black rice and "
     "with the very low measured reflectance of black rice flour near 530 nm.")

para("2. Consequence: quantitative sensitivity lives in the band wings",
     size=14, bold=True, color=DARK, style="Heading 1")
para("Simulated reflectance per launched photon at \u03c1 = 0.25 mm (5 wavelengths, anthocyanin 0\u201333 mg/g, "
     "1\u00d710\u2076 photons per run). Values at 850 and 970 nm are anthocyanin-blind and vary only with scattering "
     "and water, making them natural pigment-free reference bands:")

rows = [
    ["Anthocyanin (mg/g)", "450 nm", "530 nm", "650 nm", "850 nm", "970 nm"],
    ["0",    "6.6e-2", "5.7e-2", "4.7e-2", "3.7e-2", "3.2e-2"],
    ["0.3",  "2.4e-2", "1.5e-2", "4.5e-2", "3.7e-2", "3.2e-2"],
    ["1",    "5.1e-3", "2.2e-3", "4.2e-2", "3.7e-2", "3.2e-2"],
    ["3",    "8.8e-4", "5.0e-4", "3.4e-2", "3.7e-2", "3.2e-2"],
    ["10",   "2.2e-4", "1.4e-4", "1.8e-2", "3.7e-2", "3.2e-2"],
    ["33",   "6e-5",   "4e-5",   "4.0e-3", "3.7e-2", "3.2e-2"],
]
table = doc.add_table(rows=len(rows), cols=6)
table.style = "Table Grid"
for i, row in enumerate(rows):
    for j, val in enumerate(row):
        c = table.cell(i, j)
        c.text = ""
        r = c.paragraphs[0].add_run(val)
        r.font.size = Pt(10)
        r.bold = (i == 0)
        set_font(r, 10)
        if i == 0:
            c._tc.get_or_add_tcPr().append(
                doc.styles.element.xpath("//w:shd")[0] if False else __import__("docx.oxml", fromlist=["parse_xml"]).parse_xml(
                    f'<w:shd xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:val="clear" w:fill="EEF3F6"/>'))
doc.add_paragraph()
para("Table 1. R(\u03c1 = 0.25 mm) per launched photon vs anthocyanin content. Literature-anchored absorption "
     "(water: Pope & Fry 1997 / Smith & Baker 1981; Segelstein 1981; anthocyanin: C3G extinction); scattering "
     "coefficients, anisotropy and refractive indices are still order-of-magnitude estimates.",
     size=9, italic=True, color=LIGHT)

para("At 650 nm — on the long-wavelength wing of the C3G band — R(0.25 mm) spans 0.047 to 0.004 across "
     "0\u201333 mg/g, a 12\u00d7 dynamic range with smooth, monotonic sensitivity. The 450 nm wing saturates already "
     "above about 3 mg/g and is useful only for lightly pigmented kernels. The recommended measurement set for "
     "stage 1 (ASD, 450\u20131000 nm) is therefore: several wing wavelengths (roughly 450\u2013500 and "
     "560\u2013660 nm) for anthocyanin, the 970 nm water band for moisture/scatter normalisation, and "
     "800\u2013850 nm as a pigment-free scattering reference. The 515\u2013530 nm band centre alone cannot quantify "
     "anthocyanin in real black rice.")

if os.path.exists(FIG):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(FIG, width=Inches(5.2))
para("Figure 1. Simulated spatially resolved reflectance profiles at 0, 3 and 33 mg/g anthocyanin. The 450/530 nm "
     "curves collapse into the noise floor as pigment rises; 650 nm keeps sensitivity; 850/970 nm are unaffected "
     "by pigment.", size=9, italic=True, color=LIGHT, align=WD_ALIGN_PARAGRAPH.CENTER)

para("3. What this does NOT change", size=14, bold=True, color=DARK, style="Heading 1")
para("The finding affects wavelength strategy, not the rig geometry. The spatially resolved design (focused 0.4 mm "
     "spot, \u03c1 = 0.25\u20132.0 mm) remains necessary: it is what separates pericarp absorption from endosperm "
     "scattering, and the same rig measures the layer optical properties (\u03bcs, g, n) that the literature does "
     "not provide for rice kernels at 450\u20131000 nm — a gap confirmed by a targeted search on 20 Nov 2026 and "
     "itself a contribution of this thesis.")

para("Caveats and next steps", size=12, bold=True, color=PRIMARY, style="Heading 2")
para("(i) Replace the approximate C3G band shape with a measured extract spectrum of the actual varieties; "
     "(ii) confirm the in-vivo band peak (~530\u2013540 nm in situ); (iii) the scattering parameters shift all "
     "curves together and must be measured on white/brown reference kernels; (iv) propagate the wavelength strategy "
     "into the design spec's measurement protocol section.")

doc.save(OUT)
print("saved", OUT)
