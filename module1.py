import os
import base64
import qrcode
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch

# ==========================================
# 1. ZODIAC LOUNGE CONFIGURATION
# ==========================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

RESTAURANT_NAME = "ZODIAC LOUNGE"
PHONE_NUMBER = "08101517772"
LOGO_PATH = os.path.join(BASE_DIR, "logo.jpg")
QR_IMAGE_PATH = os.path.join(BASE_DIR, "zodiac_menu_qr.png")
PDF_OUTPUT_PATH = os.path.join(BASE_DIR, "zodiac_table_tent.pdf")

# ==========================================
# 2. ULTRA-LIGHT OFFLINE HTML MENU (Base64 = 50% Fewer QR Dots)
# ==========================================
html_menu = (
    "<meta name=viewport content='width=device-width,initial-scale=1'>"
    "<style>body{font:14px sans-serif;background:#070B24;color:#fff;padding:12px}"
    "h3{background:#fff;color:#070B24;padding:3px 8px;margin:12px 0 6px}"
    "p{display:flex;justify-content:space-between;margin:5px 0;border-bottom:1px solid #223}"
    "b{color:#ffd700}</style>"
    "<center><h2>ZODIAC LOUNGE</h2>Tel: 08101517772</center>"
    "<h3>RICE DISHES</h3>"
    "<p>Jollof/Fried/White Rice<b>N1,000</b></p>"
    "<p>Coconut/White&Beans/Local<b>N1,200</b></p>"
    "<h3>SWALLOW & SOUPS (N1,000)</h3>"
    "<p>Pounded Yam, Semo, Wheat, Eba<b>N1,000</b></p>"
    "<p>Egusi, Veg, Afang, Bitterleaf, Oha, Edo Black</p>"
    "<h3>PROTEIN</h3>"
    "<p>Beef/Chicken/Turkey/Fish/Goat<b>N5,000</b></p>"
    "<p>Cow Tail<b>N6,000</b></p>"
    "<p>Boiled Egg<b>N500</b></p>"
    "<h3>PEPPER SOUP & DELICACIES</h3>"
    "<p>Goat/Assorted/Catfish<b>N5,000</b></p>"
    "<p>Cow Tail Pepper Soup<b>N6,000</b></p>"
    "<p>Bush Meat (Soup/Sauce)<b>N7,000</b></p>"
    "<p>Catfish (Full Fish)<b>N15,000</b></p>"
    "<p>Agidi<b>N300</b></p>"
    "<p>Guinea Fowl (Half/Whole)<b>N8.5k/17k</b></p>"
    "<h3>PLATTERS</h3>"
    "<p>Platter 1 (Fries,plantain,gizzard,goat,wings,beef)<b>N50,000</b></p>"
    "<p>Platter 2 (Fries,plantain,goat,wings)<b>N30,000</b></p>"
)

# Base64 avoids %20/%3C bloat and keeps QR modules big and easy to scan
b64_html = base64.b64encode(html_menu.encode("utf-8")).decode("ascii")
data_uri = f"data:text/html;base64,{b64_html}"

qr = qrcode.QRCode(
    version=None,
    error_correction=qrcode.constants.ERROR_CORRECT_L,
    box_size=20,
    border=4,
)
qr.add_data(data_uri)
qr.make(fit=True)

# Keep 100% of QR modules unobstructed (no center logo) for instant camera lock
qr_img = qr.make_image(fill_color="black", back_color="white")
qr_img.save(QR_IMAGE_PATH, format="PNG")

# ==========================================
# 3. BUILD LARGE-FORMAT A4 TABLE TENT PDF
# ==========================================
c = canvas.Canvas(PDF_OUTPUT_PATH, pagesize=A4)
page_width, page_height = A4

tent_w = 5.4 * inch
face_h = 5.4 * inch
x_left = (page_width - tent_w) / 2
y_bottom = (page_height - (face_h * 2)) / 2

def draw_tent_face(canvas_obj, x, y, w, h, flip=False):
    canvas_obj.saveState()
    if flip:
        canvas_obj.translate(x + w, y + h)
        canvas_obj.rotate(180)
        x, y = 0, 0

    # Outer border
    canvas_obj.setStrokeColorRGB(0.03, 0.04, 0.14)
    canvas_obj.setLineWidth(2)
    canvas_obj.rect(x, y, w, h)

    # Header with Logo + Restaurant Name
    canvas_obj.setFillColorRGB(0.03, 0.04, 0.14)
    if os.path.exists(LOGO_PATH):
        canvas_obj.drawImage(LOGO_PATH, x + 0.45 * inch, y + h - 0.55 * inch, width=0.45 * inch, height=0.45 * inch, preserveAspectRatio=True)
        canvas_obj.setFont("Helvetica-Bold", 15)
        canvas_obj.drawString(x + 1.0 * inch, y + h - 0.38 * inch, f"{RESTAURANT_NAME}  •  {PHONE_NUMBER}")
    else:
        canvas_obj.setFont("Helvetica-Bold", 16)
        canvas_obj.drawCentredString(x + w / 2, y + h - 0.38 * inch, f"{RESTAURANT_NAME}  •  {PHONE_NUMBER}")

    # Massive, Unobstructed QR Code (4.3 x 4.3 inches)
    qr_size = 4.3 * inch
    qr_x = x + (w - qr_size) / 2
    qr_y = y + 0.50 * inch
    canvas_obj.drawImage(QR_IMAGE_PATH, qr_x, qr_y, width=qr_size, height=qr_size)

    # Footer prompt
    canvas_obj.setFont("Helvetica-Bold", 10)
    canvas_obj.drawCentredString(x + w / 2, y + 0.22 * inch, "SCAN FOR OFFLINE MENU (NO DATA NEEDED)")
    canvas_obj.restoreState()

draw_tent_face(c, x_left, y_bottom, tent_w, face_h, flip=False)
draw_tent_face(c, x_left, y_bottom + face_h, tent_w, face_h, flip=True)

# Dashed fold guide
c.saveState()
c.setDash(4, 4)
c.setStrokeColorRGB(0.5, 0.5, 0.5)
c.line(x_left - 0.3 * inch, y_bottom + face_h, x_left + tent_w + 0.3 * inch, y_bottom + face_h)
c.setFont("Helvetica", 8)
c.drawString(x_left + tent_w + 0.35 * inch, y_bottom + face_h - 3, "FOLD HERE")
c.restoreState()

c.save()
print(f"Done! QR Version: {qr.version} | Image Size: {qr_img.size}")
