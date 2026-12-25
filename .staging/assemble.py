import pathlib, shutil, subprocess, sys, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
STAGE = ROOT / ".staging" / "p"

# output file -> prefix of its parts (parts are joined in sorted order)
TARGETS = {
    "index.html": "index",
    "writing/five-second-qr-codes.html": "a1",
    "writing/attendance-data-protection-checklist.html": "a2",
    "README.md": "readme",
}


def main():
    groups = {}
    for out, prefix in TARGETS.items():
        parts = sorted(p for p in STAGE.glob(prefix + ".*") if p.name != "log.txt")
        if not parts:
            print("Missing parts for", out)
            return 1
        groups[out] = parts
        print(out, "parts:", [p.name for p in parts])
    for out, parts in groups.items():
        data = "".join(p.read_text(encoding="utf-8") for p in parts)
        path = ROOT / out
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data, encoding="utf-8")
        print("wrote", out, len(data))

    r = subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "pillow"])
    if r.returncode != 0:
        print("pip install retry with --break-system-packages")
        subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "--break-system-packages", "pillow"], check=True)

    from PIL import Image, ImageDraw, ImageFont
    fonts = ROOT / ".staging" / "fonts"
    fonts.mkdir(parents=True, exist_ok=True)

    def font(name, url):
        f = fonts / name
        if not f.exists():
            urllib.request.urlretrieve(url, f)
        return str(f)

    def setvar(fnt, axes):
        try:
            fnt.set_variation_by_axes(axes)
        except Exception as e:
            print("variation skipped:", e)
        return fnt

    serif_path = font("serif.ttf", "https://raw.githubusercontent.com/google/fonts/main/ofl/librebaskerville/LibreBaskerville%5Bwght%5D.ttf")
    inter_path = font("inter.ttf", "https://raw.githubusercontent.com/google/fonts/main/ofl/inter/Inter%5Bopsz%2Cwght%5D.ttf")

    hero = Image.open(ROOT / "assets" / "field-plate.png").convert("RGB")
    w = 640
    h = round(hero.height * w / hero.width)
    hero.resize((w, h), Image.LANCZOS).save(ROOT / "assets" / "field-plate.webp", "WEBP", quality=50, method=6)
    print("hero webp done")

    W, H = 1200, 630
    PAPER = (243, 237, 226)
    INK = (28, 25, 23)
    PENCIL = (92, 83, 70)
    RED = (194, 59, 34)
    BLUE = (47, 93, 140)
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([60, 0, 68, H], fill=RED)
    serif = setvar(ImageFont.truetype(serif_path, 74), [700])
    inter = setvar(ImageFont.truetype(inter_path, 27), [14, 400])
    inter_b = setvar(ImageFont.truetype(inter_path, 21), [14, 700])
    mono = setvar(ImageFont.truetype(inter_path, 19), [14, 600])
    sf = setvar(ImageFont.truetype(inter_path, 26), [14, 800])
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
    print("og jpg done")

    for rel in ["badges-video.mp4", "ai-for-everyone.pdf", "ai-for-everyone.png", "elements-of-ai.png", "assets/field-plate.png"]:
        p = ROOT / rel
        if p.exists():
            p.unlink()
    shutil.rmtree(ROOT / ".staging", ignore_errors=True)
    print("assemble complete")
    return 0


if __name__ == "__main__":
    sys.exit(main())
