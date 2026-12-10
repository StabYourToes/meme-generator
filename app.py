"""Meme Generator - preprosta Flask aplikacija, ki na sliko doda zgornji in spodnji tekst."""

import base64
import io
import os
import socket

from flask import Flask, render_template, request
from PIL import Image, ImageDraw, ImageFont, ImageOps

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # najvecja velikost slike: 10 MB

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp", "bmp"}
FONT_PATH = os.environ.get("FONT_PATH", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
MAX_WIDTH = 1000  # vecje slike pomanjsamo, da je obdelava hitrejsa


def running_in_docker():
    """Preveri, ali aplikacija tece v Docker kontejnerju."""
    return os.path.exists("/.dockerenv") or os.environ.get("RUNNING_IN_DOCKER") == "1"


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def load_font(size):
    """Nalozi pisavo. Ce pisave ni (npr. lokalno na Windowsih), uporabi privzeto pisavo Pillow."""
    try:
        return ImageFont.truetype(FONT_PATH, size)
    except OSError:
        return ImageFont.load_default(size=size)


def wrap_text(draw, text, font, max_width):
    """Razdeli tekst v vec vrstic, da ne gre cez rob slike."""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        test = f"{current} {word}".strip()
        if draw.textlength(test, font=font) <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_meme_text(image, text, position):
    """Narise bel tekst s crno obrobo na vrh ali dno slike."""
    if not text:
        return
    text = text.upper()
    draw = ImageDraw.Draw(image)
    width, height = image.size

    font_size = max(20, width // 10)
    margin = width // 20

    # Pisavo manjsamo, dokler tekst ne zasede najvec 1/3 visine slike.
    while True:
        font = load_font(font_size)
        lines = wrap_text(draw, text, font, width - 2 * margin)
        line_height = font_size + font_size // 5
        block_height = line_height * len(lines)
        if block_height <= height // 3 or font_size <= 14:
            break
        font_size -= 4

    stroke = max(2, font_size // 15)
    if position == "top":
        y = margin // 2
    else:
        y = height - block_height - margin // 2

    for line in lines:
        line_width = draw.textlength(line, font=font)
        x = (width - line_width) / 2
        draw.text((x, y), line, font=font, fill="white",
                  stroke_width=stroke, stroke_fill="black")
        y += line_height


def create_meme(file_storage, top_text, bottom_text):
    """Korak 2: obdelava slike - odpri, pomanjsaj, dodaj tekst, shrani v PNG."""
    image = Image.open(file_storage.stream)
    image = ImageOps.exif_transpose(image)  # pravilna orientacija slik s telefona
    image = image.convert("RGB")

    if image.width > MAX_WIDTH:
        ratio = MAX_WIDTH / image.width
        image = image.resize((MAX_WIDTH, int(image.height * ratio)))

    draw_meme_text(image, top_text, "top")
    draw_meme_text(image, bottom_text, "bottom")

    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


@app.route("/", methods=["GET", "POST"])
def index():
    context = {
        "in_docker": running_in_docker(),
        "container_id": socket.gethostname(),
        "meme": None,
        "error": None,
        "top_text": "",
        "bottom_text": "",
    }

    if request.method == "POST":
        # Korak 1: prejem datoteke in teksta iz HTML obrazca
        file = request.files.get("image")
        top_text = request.form.get("top_text", "").strip()
        bottom_text = request.form.get("bottom_text", "").strip()
        context["top_text"] = top_text
        context["bottom_text"] = bottom_text

        if not file or file.filename == "":
            context["error"] = "Izberi sliko."
        elif not allowed_file(file.filename):
            context["error"] = "Dovoljeni formati: " + ", ".join(sorted(ALLOWED_EXTENSIONS))
        else:
            try:
                png_bytes = create_meme(file, top_text, bottom_text)
                # Korak 3: vrnitev slike - kot base64, da se prikaze direktno v brskalniku
                context["meme"] = base64.b64encode(png_bytes).decode("ascii")
            except Exception as exc:  # npr. pokvarjena slika
                context["error"] = f"Slike ni bilo mogoce obdelati: {exc}"

    return render_template("index.html", **context)


@app.errorhandler(413)
def too_large(_error):
    return render_template("index.html", in_docker=running_in_docker(),
                           container_id=socket.gethostname(), meme=None,
                           error="Slika je prevelika (najvec 10 MB).",
                           top_text="", bottom_text=""), 413


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
