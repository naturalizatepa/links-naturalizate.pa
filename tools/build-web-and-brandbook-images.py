"""Genera las imágenes de uso web y las láminas del brandbook.

Uso: python3 tools/build-web-and-brandbook-images.py
Requiere Pillow (ya disponible en el entorno de trabajo).
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "assets" / "brand" / "web"
BB = ROOT / "assets" / "brand" / "brandbook"
WEB.mkdir(parents=True, exist_ok=True)
BB.mkdir(parents=True, exist_ok=True)

NAVY = (13, 27, 42)
NAVY_MID = (27, 58, 87)
NAVY_SOFT = (40, 75, 104)
GOLD = (197, 165, 114)
GOLD_DARK = (165, 129, 77)
IVORY = (245, 241, 232)
WHITE = (255, 255, 255)
SLATE = (92, 103, 114)
INK = (33, 37, 41)
LINE = (228, 224, 214)

GEORGIA = "/System/Library/Fonts/Supplemental/Georgia.ttf"
GEORGIA_BOLD = "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"
GEORGIA_ITALIC = "/System/Library/Fonts/Supplemental/Georgia Italic.ttf"
ARIAL = "/System/Library/Fonts/Supplemental/Arial.ttf"
ARIAL_BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"

def font(path, size):
    return ImageFont.truetype(path, size)

def save_jpg(img, path, quality=86):
    img.convert("RGB").save(path, "JPEG", quality=quality, optimize=True, progressive=True)
    print(path.relative_to(ROOT))

def save_png(img, path):
    img.save(path, "PNG", optimize=True)
    print(path.relative_to(ROOT))

def web_images():
    hero = Image.open(ROOT / "assets" / "img" / "oficina-panama.jpg").convert("RGB")
    for width in (1728, 1040, 720, 480):
        ratio = width / hero.width
        resized = hero.resize((width, max(1, round(hero.height * ratio))), Image.LANCZOS)
        save_jpg(resized, WEB / f"hero-oficina-{width}.jpg")
        resized.save(WEB / f"hero-oficina-{width}.webp", "WEBP", quality=82, method=6)
        print((WEB / f"hero-oficina-{width}.webp").relative_to(ROOT))

    portrait = Image.open(ROOT / "perfil-villarreal.png").convert("RGB")
    # Recorte cuadrado superior, como el retrato del sitio.
    side = min(portrait.width, portrait.height)
    left = (portrait.width - side) // 2
    top = max(0, int((portrait.height - side) * 0.08))
    square = portrait.crop((left, top, left + side, top + side))
    for width in (800, 480, 320):
        resized = square.resize((width, width), Image.LANCZOS)
        save_jpg(resized, WEB / f"retrato-alfonso-{width}.jpg")
        resized.save(WEB / f"retrato-alfonso-{width}.webp", "WEBP", quality=84, method=6)
        print((WEB / f"retrato-alfonso-{width}.webp").relative_to(ROOT))

    # Retrato vertical 2:3 para la ficha del despacho.
    for width in (480, 720):
        height = round(width * 1.5)
        ratio = max(width / portrait.width, height / portrait.height)
        resized = portrait.resize((round(portrait.width * ratio), round(portrait.height * ratio)), Image.LANCZOS)
        left = (resized.width - width) // 2
        top = 0
        crop = resized.crop((left, top, left + width, top + height))
        save_jpg(crop, WEB / f"retrato-vertical-{width}.jpg")
        crop.save(WEB / f"retrato-vertical-{width}.webp", "WEBP", quality=84, method=6)
        print((WEB / f"retrato-vertical-{width}.webp").relative_to(ROOT))

def canvas(w, h, bg):
    return Image.new("RGB", (w, h), bg)

def centered_text(draw, text, y, f, fill, width):
    box = draw.textbbox((0, 0), text, font=f)
    draw.text(((width - (box[2] - box[0])) / 2, y), text, font=f, fill=fill)

def brandbook_cover():
    w, h = 1600, 900
    img = canvas(w, h, NAVY)
    d = ImageDraw.Draw(img)
    # Degradado radial suave
    glow = Image.new("RGB", (w, h), NAVY)
    gd = ImageDraw.Draw(glow)
    for r in range(900, 0, -12):
        a = int(20 * (1 - r / 900))
        gd.ellipse((w/2-r, -r*0.55, w/2+r, r*1.1), fill=(27 + a, 58 + a, 87 + a))
    img = Image.blend(img, glow, 0.55)
    d = ImageDraw.Draw(img)
    d.rectangle((34, 34, w-34, h-34), outline=GOLD, width=2)
    logo = Image.open(ROOT / "assets/brand/logos/logo-dark-800.png").convert("RGBA")
    logo.thumbnail((470, 200), Image.LANCZOS)
    img.paste(logo, ((w-logo.width)//2, 190), logo)
    centered_text(d, "BRAND BOOK", 430, font(GEORGIA_BOLD, 78), WHITE, w)
    centered_text(d, "Identidad visual y sistema de marca", 540, font(GEORGIA_ITALIC, 32), GOLD, w)
    centered_text(d, "ALFONSO VILLARREAL · ABOGADO", 640, font(ARIAL_BOLD, 20), (220, 226, 232), w)
    d.line((w/2-140, 700, w/2+140, 700), fill=GOLD, width=2)
    centered_text(d, "VERSIÓN 1.0 · 2026 · CIUDAD DE PANAMÁ", 728, font(ARIAL, 17), (180, 192, 204), w)
    save_png(img, BB / "portada-brandbook.png")

def logo_grid():
    w, h = 1600, 900
    img = canvas(w, h, IVORY)
    d = ImageDraw.Draw(img)
    d.text((80, 56), "Sistema de logotipo", font=font(GEORGIA_BOLD, 44), fill=NAVY)
    d.text((80, 118), "Versiones aprobadas · usar siempre los archivos originales", font=font(ARIAL, 19), fill=SLATE)
    tiles = [
        ("logo-principal-800.png", "Principal", WHITE),
        ("logo-horizontal-800.png", "Horizontal", WHITE),
        ("icono-navy-512.png", "Isotipo", WHITE),
        ("logo-blanco-800.png", "Invertido", NAVY),
        ("logo-dark-800.png", "Blanco + dorado", NAVY),
        ("icono-dorado-512.png", "Isotipo dorado", WHITE),
    ]
    x0, y0, gap, tw, th = 80, 190, 24, 466, 300
    for i, (file, label, bg) in enumerate(tiles):
        col, row = i % 3, i // 3
        x, y = x0 + col * (tw + gap), y0 + row * (th + gap + 44)
        d.rounded_rectangle((x, y, x + tw, y + th), radius=3, fill=bg, outline=LINE, width=1)
        logo = Image.open(ROOT / "assets/brand/logos" / file).convert("RGBA")
        logo.thumbnail((tw - 90, th - 90), Image.LANCZOS)
        img.paste(logo, (x + (tw-logo.width)//2, y + (th-logo.height)//2), logo)
        d.text((x + 4, y + th + 10), label, font=font(ARIAL_BOLD, 18), fill=NAVY)
        d.text((x + 4, y + th + 32), file, font=font(ARIAL, 14), fill=SLATE)
    save_png(img, BB / "grilla-logotipos.png")

def type_specimen():
    w, h = 1600, 900
    img = canvas(w, h, IVORY)
    d = ImageDraw.Draw(img)
    d.text((80, 56), "Tipografía", font=font(GEORGIA_BOLD, 44), fill=NAVY)
    d.text((80, 118), "Playfair Display para la autoridad · Inter para la claridad", font=font(ARIAL, 19), fill=SLATE)
    # Panel serif
    d.rounded_rectangle((80, 190, 780, 800), radius=3, fill=WHITE, outline=LINE, width=1)
    d.text((120, 230), "PLAYFAIR DISPLAY", font=font(ARIAL_BOLD, 18), fill=GOLD_DARK)
    d.text((120, 270), "Aa", font=font(GEORGIA_BOLD, 190), fill=NAVY)
    d.text((120, 500), "Estrategia legal", font=font(GEORGIA_BOLD, 58), fill=NAVY)
    d.text((120, 580), "antes de la demanda.", font=font(GEORGIA_ITALIC, 52), fill=NAVY_MID)
    d.text((120, 680), "ABCDEFGHIJKLMNÑOPQRSTUVWXYZ", font=font(GEORGIA, 24), fill=SLATE)
    d.text((120, 718), "abcdefghijklmnñopqrstuvwxyz · 0123456789", font=font(GEORGIA, 22), fill=SLATE)
    # Panel sans
    d.rounded_rectangle((820, 190, 1520, 800), radius=3, fill=WHITE, outline=LINE, width=1)
    d.text((860, 230), "INTER", font=font(ARIAL_BOLD, 18), fill=GOLD_DARK)
    d.text((860, 270), "Aa", font=font(ARIAL_BOLD, 190), fill=NAVY)
    d.text((860, 500), "Claridad en cada", font=font(ARIAL_BOLD, 48), fill=NAVY)
    d.text((860, 560), "paso del encargo.", font=font(ARIAL, 44), fill=NAVY_MID)
    d.text((860, 680), "ABCDEFGHIJKLMNÑOPQRSTUVWXYZ", font=font(ARIAL, 24), fill=SLATE)
    d.text((860, 718), "abcdefghijklmnñopqrstuvwxyz · 0123456789", font=font(ARIAL, 22), fill=SLATE)
    save_png(img, BB / "tipografia.png")

def collage(paths, out, title, cols, tile_w, tile_h, bg=IVORY):
    gap = 24
    rows = (len(paths) + cols - 1) // cols
    w = 80 * 2 + cols * tile_w + (cols - 1) * gap
    h = 200 + rows * tile_h + (rows - 1) * gap + 50
    img = canvas(w, h, bg)
    d = ImageDraw.Draw(img)
    d.text((80, 52), title, font=font(GEORGIA_BOLD, 42), fill=NAVY)
    d.text((80, 110), "Aplicaciones listas para usar · archivos originales en assets/brand/", font=font(ARIAL, 18), fill=SLATE)
    for i, path in enumerate(paths):
        col, row = i % cols, i // cols
        x, y = 80 + col * (tile_w + gap), 180 + row * (tile_h + gap)
        tile = Image.open(path).convert("RGB")
        tile.thumbnail((tile_w, tile_h), Image.LANCZOS)
        d.rounded_rectangle((x, y, x + tile_w, y + tile_h), radius=3, fill=WHITE, outline=LINE, width=1)
        img.paste(tile, (x + (tile_w-tile.width)//2, y + (tile_h-tile.height)//2))
    save_png(img, out)

def applications():
    social = [
        ROOT / "assets/brand/social/og-image-1200x630.png",
        ROOT / "assets/brand/social/instagram-post-1080x1080.png",
        ROOT / "assets/brand/social/instagram-story-1080x1920.png",
        ROOT / "assets/brand/social/linkedin-cover-1584x396.png",
        ROOT / "assets/brand/social/facebook-cover-820x312.png",
        ROOT / "assets/brand/social/whatsapp-perfil-500x500.png",
    ]
    collage(social, BB / "mockup-redes.png", "Redes sociales y web", 3, 420, 260)
    print_assets = [
        ROOT / "assets/brand/print/tarjeta-frente-1063x591.png",
        ROOT / "assets/brand/print/tarjeta-reverso-1063x591.png",
        ROOT / "assets/brand/print/membrete-a4-1240x1754.png",
        ROOT / "assets/brand/print/firma-correo-600x220.png",
    ]
    collage(print_assets, BB / "mockup-papeleria.png", "Papelería y firma", 2, 640, 400)

def web_mockup():
    shot = Path("/tmp/current-home.png")
    if not shot.exists():
        return
    w, h = 1600, 1000
    img = canvas(w, h, NAVY)
    d = ImageDraw.Draw(img)
    d.text((80, 52), "Aplicación web", font=font(GEORGIA_BOLD, 42), fill=WHITE)
    d.text((80, 110), "Portada del sitio · navy, marfil y dorado en proporción 60·30·10", font=font(ARIAL, 18), fill=(190, 201, 212))
    page = Image.open(shot).convert("RGB")
    page.thumbnail((1360, 760), Image.LANCZOS)
    frame = (120, 170, 1480, 930)
    d.rounded_rectangle(frame, radius=6, fill=WHITE)
    img.paste(page, (120 + (1360-page.width)//2, 170 + (760-page.height)//2))
    save_png(img, BB / "mockup-web.png")

if __name__ == "__main__":
    web_images()
    brandbook_cover()
    logo_grid()
    type_specimen()
    applications()
    web_mockup()
