import os
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.pdfgen import canvas


def build_pdf_report(summary: dict, path: str = "business_report.pdf") -> str:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    c = canvas.Canvas(path, pagesize=letter)
    width, height = letter
    styles = getSampleStyleSheet()
    title_style = styles["Title"]
    normal_style = styles["Normal"]

    c.setFont("Helvetica-Bold", 18)
    c.drawString(40, height - 60, "SaaS Business Intelligence Report")
    c.setFont("Helvetica", 11)
    c.drawString(40, height - 90, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")

    y = height - 130
    for key, value in summary.items():
        if y < 80:
            c.showPage()
            y = height - 80
            c.setFont("Helvetica", 11)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(40, y, f"{key}")
        c.setFont("Helvetica", 11)
        c.drawString(220, y, str(value))
        y -= 24

    c.save()
    return path
