import pathlib, shutil, subprocess, sys, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
STAGE = ROOT / ".staging" / "p"

FILES = {
    "index.html": ["index.00", "index.01", "index.02", "index.03", "index.04", "index.05", "index.06", "index.07", "index.08", "index.09", "index.10", "index.11", "index.12", "index.13", "index.14", "index.15", "index.16", "index.17", "index.18", "index.19", "index.20", "index.21"],
    "writing/five-second-qr-codes.html": ["a1.00", "a1.01", "a1.02", "a1.03", "a1.04", "a1.05"],
    "writing/attendance-data-protection-checklist.html": ["a2.00", "a2.01", "a2.02", "a2.03", "a2.04", "a2.05"],
    "README.md": ["readme.00"],
}


def main():
    missing = [p for parts in FILES.values() for p in parts if not (STAGE / p).exists()]
    if missing:
        print("Missing parts:", missing)
        return 1
    for out, parts in FILES.items():
        data = "".join((STAGE / p).read_text(encoding="utf-8") for p in parts)
        path = ROOT / out
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data, encoding="utf-8")
        print("wrote", out, len(data))

    subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "pillow"], check=True)
    from PIL import Image, ImageDraw, ImageFont
    fonts = ROOT / ".staging" / "fonts"
    fonts.mkdir(parents=True, exist_ok=True)

    def font(name, url):
        f = fonts / name
        if not f.exists():
            urllib.request.urlretrieve(url, f)
        return str(f)

    serif_path = font("serif.ttf", "https://raw.githubusercontent.com/google/fonts/main/ofl/librebaskerville/LibreBaskerville%5Bwght%5D.ttf")
    inter_path = font("inter.ttf", "https://raw.githubusercontent.com/google/fonts/main/ofl/inter/Inter%5Bopsz%2Cwght%5D.ttf")

    hero = Image.open(ROOT / "assets" / "field-plate.png").convert("RGB")
    w = 640
    h = round(hero.height * w / hero.width)
    hero.resize((w, h), Image.LANCZOS).save(ROOT / "assets" / "field-plate.webp", "WEBP", quality=50, method=6)

    W, H = 1200, 630
    PAPER = (243, 237, 226)
    INK = (28, 25, 23)
    PENCIL = (92, 83, 70)
    RED = (194, 59, 34)
    BLUE = (47, 93, 140)
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([60, 0, 68, H], fill=RED)
    serif = ImageFont.truetype(serif_path, 74)
    serif.set_variation_by_axes([700])
    inter = ImageFont.truetype(inter_path, 27)
    inter.set_variation_by_axes([14, 400])
    inter_b = ImageFont.truetype(inter_path, 21)
    inter_b.set_variation_by_axes([14, 700])
    mono = ImageFont.truetype(inter_path, 19)
    mono.set_variation_by_axes([14, 600])
    sf = ImageFont.truetype(inter_path, 26)
    sf.set_variation_by_axes([14, 800])
    x = 110
    d.text((x, 78), "PIXEL  ·  LAW STUDENT  ·  CYBERSECURITY RESEARCHER  ·  BUILDER", font=mono, fill=RED)
    d.text((x, 128), "Shadrack Baraka", font=serif, fill=INK)
    d.text((x, 212), "Mwahanga", font=serif, fill=INK)
    d.rectangle([x, 322, x + 120, 327], fill=RED)
    for i, line in enumerate(["Law student at Kabarak University.", "Cybersecurity researcher and programmer.", "Founder and Business Development Manager", "at Byttecraft Limited."]):
        d.text((x, 348 + i * 38), line, font=inter, fill=PENCIL)
    stamp = "FIELD COPY"
    sw = d.textlength(stamp, font=sf)
    box = Image.new("RGBA", (int(sw) + 40, 56), (0, 0, 0, 0))
    bd = ImageDraw.Draw(box)
    bd.rectangle([0, 0, int(sw) + 39, 55], outline=RED + (255,), width=4)
    bd.text((20, 12), stamp, font=sf, fill=RED + (255,))
    box = box.rotate(-8, expand=True, resample=Image.BICUBIC)
    img.paste(box, (W - 310, 92), box)
    d.text((x, H - 58), "shadrack-portfolio-alpha.vercel.app", font=inter_b, fill=BLUE)
    d.text((W - 360, H - 58), "Byttecraft Limited · Reg. 54349", font=inter_b, fill=PENCIL)
    img.save(ROOT / "assets" / "og.jpg", "JPEG", quality=80, optimize=True, progressive=True)

    for rel in ["badges-video.mp4", "ai-for-everyone.pdf", "ai-for-everyone.png", "elements-of-ai.png", "assets/field-plate.png"]:
        p = ROOT / rel
        if p.exists():
            p.unlink()
    shutil.rmtree(ROOT / ".staging", ignore_errors=True)
    wf = ROOT / ".github" / "workflows" / "build-site.yml"
    if wf.exists():
        wf.unlink()
    print("assemble complete")
    return 0


if __name__ == "__main__":
    sys.exit(main())
