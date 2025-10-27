from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
PDF_NAME = "sample.pdf"
SRC_TXT = "pdf_source.txt"

def create_pdf():
    base = Path(__file__).parent
    txt_path = base / SRC_TXT
    pdf_path = base / PDF_NAME

    # ✅ 日本語フォント登録
    pdfmetrics.registerFont(UnicodeCIDFont("HeiseiMin-W3"))

    # ✅ A4 PDF
    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        leftMargin=50,
        rightMargin=50,
        topMargin=50,
        bottomMargin=50,
    )

    text = txt_path.read_text(encoding="utf-8")

    # ✅ スタイル定義（自動折り返し対応）
    styles = getSampleStyleSheet()
    jp_style = ParagraphStyle(
        'Japanese',
        parent=styles['Normal'],
        fontName='HeiseiMin-W3',
        fontSize=11,
        leading=16,  # 行間
    )

    story = []

    for line in text.split("\n"):
        if line.strip() == "":
            story.append(Spacer(1, 12))
        else:
            story.append(Paragraph(line, jp_style))
            story.append(Spacer(1, 6))

    doc.build(story)
    print(f"[OK] Generated Japanese PDF (no cutoff): {pdf_path}")

if __name__ == "__main__":
    create_pdf()
