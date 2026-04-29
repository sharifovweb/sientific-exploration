import qrcode
from PIL import Image
import io
from reportlab.lib.utils import ImageReader

# QR_CONFIG stores the coordinates (x, y) and size for each certificate template.
# Coordinates are in points (1/72 inch) for ReportLab.
# Note: ReportLab (0,0) is bottom-left.
QR_CONFIG = {
    "certificate_1": {  # Page 1
        "x": 70.8,
        "y": 92.6,
        "size": 89
    },
    "certificate_2": {  # Page 2
        "x": 70.8,
        "y": 88.9,
        "size": 89
    },
    "certificate_3": {  # Page 3
        "x": 70.8,
        "y": 121.0,
        "size": 89
    },
    "certificate_4": {  # Placeholder
        "x": 0,
        "y": 0,
        "size": 0
    },
    "certificate_5": {  # Placeholder
        "x": 0,
        "y": 0,
        "size": 0
    }
}

def generate_qr_code(link: str, size: int) -> Image:
    """Generates a QR code image with black modules and white background."""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=1,
    )
    qr.add_data(link)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    # Resize to exactly the requested size (converted to pixels for Pillow)
    # Since ReportLab coordinates are in points, and we want pixel-perfect,
    # we'll assume 300 DPI for the size if needed, but here we just need a square image.
    img = img.resize((int(size * 4), int(size * 4)), Image.Resampling.LANCZOS)
    return img.convert("RGB")

def draw_qr_on_pdf(can, template_type, qr_link):
    """Draws a QR code on the ReportLab canvas based on the template type."""
    if template_type not in QR_CONFIG:
        return
    
    config = QR_CONFIG[template_type]
    x, y, size = config["x"], config["y"], config["size"]
    
    if size <= 0 or not qr_link:
        return

    # 1. Cover with white rectangle to hide the old QR
    can.setFillColorRGB(1, 1, 1)
    can.rect(x - 2, y - 2, size + 4, size + 4, fill=1, stroke=0) # Slight margin to be sure
    
    # 2. Generate QR
    # We generate a higher resolution image for better quality in PDF
    qr_img = generate_qr_code(qr_link, int(size * 4))
    
    # 3. Draw on canvas
    buf = io.BytesIO()
    qr_img.save(buf, format='PNG')
    buf.seek(0)
    can.drawImage(ImageReader(buf), x, y, width=size, height=size, mask='auto')
