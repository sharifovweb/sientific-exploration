import os
import io
import re
from datetime import datetime
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from dotenv import load_dotenv

load_dotenv()

TEMPLATE_PATH = os.getenv("TEMPLATE_PATH", "template/certificate_template.pdf")
PX_TO_PT = 72 / 300
WIN_FONTS = "C:/Windows/Fonts/"

def register_fonts():
    try:
        pdfmetrics.registerFont(TTFont('Times-Bold', WIN_FONTS + 'timesbd.ttf'))
        pdfmetrics.registerFont(TTFont('Times-BoldItalic', WIN_FONTS + 'timesbi.ttf'))
        return 'Times-Bold', 'Times-BoldItalic'
    except:
        return 'Helvetica-Bold', 'Helvetica-BoldOblique'

FONT_AUTH, FONT_TITLE = register_fonts()
AUTH_SIZE = 60 * PX_TO_PT
TITLE_SIZE = 50 * PX_TO_PT
DATE_SIZE = 50 * PX_TO_PT

from qr_utils import draw_qr_on_pdf

def create_overlay(article_data, author_name, page_size, qr_link=None):
    packet = io.BytesIO()
    can = canvas.Canvas(packet, pagesize=page_size)
    def get_x(px): return px * PX_TO_PT
    def get_y(py): return (3508 - py) * PX_TO_PT

    # QR Code
    if qr_link:
        draw_qr_on_pdf(can, "certificate_1", qr_link)

    # Author
    can.setFont(FONT_AUTH, AUTH_SIZE)
    can.setFillColorRGB(0.8, 0, 0)
    can.drawCentredString(get_x(2480/2), get_y(1760), author_name)

    # Title
    can.setFont(FONT_TITLE, TITLE_SIZE)
    can.setFillColorRGB(0.8, 0, 0)
    title = article_data['title']
    max_w = 1800 * PX_TO_PT
    words = title.split()
    lines, line = [], []
    for word in words:
        line.append(word)
        if can.stringWidth(" ".join(line), FONT_TITLE, TITLE_SIZE) > max_w:
            lines.append(" ".join(line[:-1]))
            line = [word]
    lines.append(" ".join(line))
    curr_y = get_y(2100)
    for l in lines:
        can.drawCentredString(get_x(2480/2), curr_y, l)
        curr_y -= TITLE_SIZE + 5

    # Date
    today = datetime.now().strftime("%Y-%m-%d")
    can.setFont(FONT_AUTH, DATE_SIZE)
    can.setFillColorRGB(0, 0, 0)
    can.drawCentredString(get_x(1900), get_y(2960), today)

    can.save()
    packet.seek(0)
    return packet

def generate_page_v1(article_data, author_name, template_page, qr_link=None):
    """Generates Page 1 and returns the merged page object"""
    page_size = (float(template_page.mediabox.width), float(template_page.mediabox.height))
    overlay_pdf = create_overlay(article_data, author_name, page_size, qr_link=qr_link)
    overlay_reader = PdfReader(overlay_pdf)
    template_page.merge_page(overlay_reader.pages[0])
    return template_page
