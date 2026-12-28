from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[3]

OUTPUT_PATH = PROJECT_ROOT / "submission" / "deliverables"
OUTPUT_PATH.mkdir(parents=True, exist_ok=True)

prs = Presentation()
prs.slide_width = Inches(13.33)
prs.slide_height = Inches(7.5)

slide = prs.slides.add_slide(prs.slide_layouts[6])

NAVY = RGBColor(20, 35, 60)
BLUE = RGBColor(45, 115, 180)
LIGHT_BLUE = RGBColor(225, 238, 250)
WHITE = RGBColor(255, 255, 255)
GREY = RGBColor(185, 195, 210)
GREEN = RGBColor(75, 170, 125)
ORANGE = RGBColor(240, 155, 65)

background = slide.background
background.fill.solid()
background.fill.fore_color.rgb = NAVY

def add_text(text, x, y, width, height, size,
             color=WHITE, bold=False,
             alignment=PP_ALIGN.LEFT):

    box = slide.shapes.add_textbox(
        Inches(x),
        Inches(y),
        Inches(width),
        Inches(height)
    )

    frame = box.text_frame
    frame.word_wrap = True

    paragraph = frame.paragraphs[0]
    paragraph.text = text
    paragraph.alignment = alignment

    paragraph.font.size = Pt(size)
    paragraph.font.bold = bold
    paragraph.font.color.rgb = color

    return box


def add_card(x, y, width, height, title,
             value, subtitle, accent_color):

    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(x),
        Inches(y),
        Inches(width),
        Inches(height)
    )

    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor(34, 52, 80)
    shape.line.color.rgb = RGBColor(65, 85, 110)

    add_text(
        title, x + 0.2, y + 0.2,
        width - 0.4, 0.35,
        13, GREY, True
    )

    add_text(
        value, x + 0.2, y + 0.7,
        width - 0.4, 0.65,
        27, accent_color, True
    )

    add_text(
        subtitle, x + 0.2, y + 1.4,
        width - 0.4, 0.45,
        10, WHITE
    )

add_text(
    "SHOEBADOO | CUSTOMER ANALYTICS",
    0.6, 0.35, 8, 0.3,
    11, GREY, True
)

add_text(
    "Unsere Kunden sind unser größtes Potenzial.",
    0.6, 0.85, 12, 0.65,
    25, WHITE, True
)

add_text(
    "Customer Segmentation & CRM Opportunities | 31.12.2024",
    0.6, 1.55, 10, 0.35,
    12, GREY
)

add_card(
    0.6, 2.2, 3.8, 2.1,
    "CHAMPIONS",
    "21,4 %",
    "10.707 Kunden generieren 20,97 Mio. € Umsatz.",
    GREEN
)

add_card(
    4.75, 2.2, 3.8, 2.1,
    "AT RISK",
    "19,5 %",
    "9.734 Kunden mit erhöhtem Abwanderungsrisiko.",
    ORANGE
)

add_card(
    8.9, 2.2, 3.8, 2.1,
    "STORE VS. ONLINE",
    "+6,8 %",
    "Höherer durchschnittlicher Bestellwert im Store.",
    LIGHT_BLUE
)

add_text(
    "WAS SOLLTEN WIR JETZT TUN?",
    0.6, 4.8, 6, 0.4,
    15, WHITE, True
)

recommendations = [
    ("01", "CHAMPIONS BINDEN",
     "Exklusive Angebote und personalisierte Empfehlungen."),

    ("02", "AT RISK REAKTIVIEREN",
     "Gezielte Kampagnen für Kunden mit nachlassender Aktivität."),

    ("03", "OMNICHANNEL STÄRKEN",
     "Online- und Store-Erlebnisse stärker miteinander verbinden.")
]

for i, (number, title, description) in enumerate(recommendations):

    y = 5.35 + i * 0.55

    add_text(
        number, 0.7, y, 0.5, 0.3,
        12, BLUE, True
    )

    add_text(
        title, 1.35, y, 3.0, 0.3,
        11, WHITE, True
    )

    add_text(
        description, 4.5, y, 8.0, 0.3,
        10, GREY
    )

add_text(
    "Ein zentraler Customer Feature Layer schafft die Grundlage "
    "für eine konsistente, datengetriebene CRM-Steuerung.",
    0.6, 7.1, 12, 0.25,
    10, GREY
)

output_file = OUTPUT_PATH / "highlight_slide.pptx"

prs.save(output_file)

print("Highlight slide successfully created!")
print(f"Saved to: {output_file}")