import io
from typing import Any, Dict

import qrcode
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas


FOREST_GREEN = colors.HexColor("#173F3A")
IVORY = colors.HexColor("#F5F0E8")
CORAL = colors.HexColor("#E9A58D")
SAGE = colors.HexColor("#D9E8C5")
CHARCOAL = colors.HexColor("#242B28")


def generate_certificate_pdf_bytes(cert: Dict[str, Any], verification_url: str) -> bytes:
    """Generate a printable A4 landscape PDF certificate with an embedded QR code."""
    buffer = io.BytesIO()
    width, height = landscape(A4)
    c = canvas.Canvas(buffer, pagesize=landscape(A4))
    c.setTitle(f"SkillSwap AI Certificate - {cert.get('certificate_id', '')}")

    # Background & decorative borders
    c.setFillColor(IVORY)
    c.rect(0, 0, width, height, fill=1, stroke=0)

    c.setStrokeColor(FOREST_GREEN)
    c.setLineWidth(4)
    c.rect(24, 24, width - 48, height - 48, fill=0, stroke=1)

    c.setStrokeColor(SAGE)
    c.setLineWidth(2)
    c.rect(34, 34, width - 68, height - 68, fill=0, stroke=1)

    # Top accent bar
    c.setFillColor(FOREST_GREEN)
    c.rect(34, height - 104, width - 68, 70, fill=1, stroke=0)

    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 20)
    c.drawString(56, height - 74, "SKILLSWAP AI")
    c.setFont("Helvetica", 10)
    c.setFillColor(SAGE)
    c.drawString(56, height - 90, "Learn Anything. Teach Something. Grow Together.")

    c.setFillColor(CORAL)
    c.setFont("Helvetica-Bold", 11)
    c.drawRightString(width - 56, height - 76, "CERTIFICATE OF COMPLETION")

    # Main content
    center_x = width / 2.0
    c.setFillColor(CHARCOAL)
    c.setFont("Helvetica", 12)
    c.drawCentredString(center_x, height - 150, "This is to certify that")

    c.setFillColor(FOREST_GREEN)
    c.setFont("Helvetica-Bold", 30)
    c.drawCentredString(center_x, height - 195, cert.get("recipient_name_snapshot", "Learner"))

    c.setStrokeColor(CORAL)
    c.setLineWidth(1.5)
    c.line(center_x - 180, height - 208, center_x + 180, height - 208)

    c.setFillColor(CHARCOAL)
    c.setFont("Helvetica", 13)
    c.drawCentredString(
        center_x,
        height - 238,
        "has successfully completed all verified requirements for",
    )

    c.setFillColor(FOREST_GREEN)
    c.setFont("Helvetica-Bold", 22)
    c.drawCentredString(center_x, height - 275, cert.get("entity_title_snapshot", "Learning Program"))

    cert_type_label = (cert.get("certificate_type") or "course_completion").replace("_", " ").title()
    c.setFillColor(CHARCOAL)
    c.setFont("Helvetica", 11)
    c.drawCentredString(center_x, height - 302, f"Program Category: {cert_type_label}")

    # Metadata footer
    issued_at = str(cert.get("issued_at", ""))[:10]
    completion_date = str(cert.get("completion_date", ""))[:10]
    c.setFont("Helvetica-Bold", 10)
    c.setFillColor(FOREST_GREEN)
    c.drawString(64, 118, f"Issued By: {cert.get('issuer_name', 'SkillSwap AI')}")
    c.setFont("Helvetica", 10)
    c.setFillColor(CHARCOAL)
    c.drawString(64, 100, f"Issue Date: {issued_at}")
    c.drawString(64, 84, f"Completion Date: {completion_date}")
    c.drawString(64, 68, f"Certificate ID: {cert.get('certificate_id', '')}")
    c.drawString(64, 52, f"Verify at: {verification_url}")

    # QR Code
    qr = qrcode.QRCode(version=1, box_size=4, border=2)
    qr.add_data(verification_url)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="#173F3A", back_color="#FFFFFF").convert("RGB")
    qr_bytes = io.BytesIO()
    qr_img.save(qr_bytes, format="PNG")
    qr_bytes.seek(0)
    c.drawImage(ImageReader(qr_bytes), width - 154, 54, width=92, height=92)

    if cert.get("status") == "revoked":
        c.saveState()
        c.translate(center_x, height / 2.0)
        c.rotate(25)
        c.setFillColor(colors.Color(0.8, 0.1, 0.1, alpha=0.25))
        c.setFont("Helvetica-Bold", 64)
        c.drawCentredString(0, 0, "REVOKED")
        c.restoreState()

    c.showPage()
    c.save()
    return buffer.getvalue()
