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
        return 'Times-Bold'
    except:
        return 'Helvetica-Bold'

FONT_AUTH = register_fonts()
AUTH_SIZE = 60 * PX_TO_PT
DATE_SIZE = 50 * PX_TO_PT

from qr_utils import draw_qr_on_pdf

def create_overlay(article_data, author_name, page_size, qr_link=None):
    packet = io.BytesIO()
    can = canvas.Canvas(packet, pagesize=page_size)
    def get_x(px): return px * PX_TO_PT
    def get_y(py): return (3508 - py) * PX_TO_PT

    # QR Code
    if qr_link:
        draw_qr_on_pdf(can, "certificate_3", qr_link)

    can.setFont(FONT_AUTH, AUTH_SIZE)
    can.setFillColorRGB(0.8, 0, 0)
    can.drawCentredString(get_x(2480/2), get_y(1850), author_name)

    today = datetime.now().strftime("%Y-%m-%d")
    can.setFont(FONT_AUTH, DATE_SIZE)
    can.setFillColorRGB(0, 0, 0)
    can.drawCentredString(get_x(1950), get_y(2850), today)

    can.save()
    packet.seek(0)
    return packet

def generate_page_v3(article_data, author_name, template_page, qr_link=None):
    page_size = (float(template_page.mediabox.width), float(template_page.mediabox.height))
    overlay_pdf = create_overlay(article_data, author_name, page_size, qr_link=qr_link)
    overlay_reader = PdfReader(overlay_pdf)
    template_page.merge_page(overlay_reader.pages[0])
    return template_page
