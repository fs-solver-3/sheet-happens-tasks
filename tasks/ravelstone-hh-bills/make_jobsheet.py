"""Render the MOP job sheet scan (picture) for the Ashford CT change."""
import os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
random.seed(812)
W, H = 1240, 960
img = Image.new("RGB", (W, H), (246, 244, 238))
d = ImageDraw.Draw(img)
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FM = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
t = lambda s: ImageFont.truetype(F, s)
tb = lambda s: ImageFont.truetype(FB, s)
hand = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", 26)
d.text((60, 40), "KESTREL METERING SERVICES LTD", font=tb(34), fill=(20, 40, 90))
d.text((60, 86), "Meter Operator - Field Job Sheet", font=t(24), fill=(40, 40, 40))
d.rectangle((40, 130, W - 40, H - 40), outline=(60, 60, 60), width=2)
rows = [
    ("Job ref", "KMS-260812-01"), ("Date", "12/08/2026"), ("Customer", "Ravelstone Foods Ltd"),
    ("Site", "Unit 4, Orbital Park, Ashford TN24"), ("Meter serial", "K19A04217 (unchanged)"),
    ("Work type", "Metering CT replacement - load increase"),
]
y = 150
for k, v in rows:
    d.text((70, y), k, font=tb(22), fill=(30, 30, 30))
    d.text((330, y), v, font=hand, fill=(15, 25, 120))
    d.line((320, y + 32, W - 70, y + 32), fill=(170, 170, 170), width=1)
    y += 48
y += 10
d.text((70, y), "Measurement transformers", font=tb(24), fill=(30, 30, 30)); y += 44
hdr = ["", "Ratio", "Class", "Serials"]
xs = [70, 330, 560, 760]
for x, h in zip(xs, hdr):
    d.text((x, y), h, font=tb(22), fill=(30, 30, 30))
y += 40
for lab, ratio, cls, ser in [("Removed", "400/5 A", "0.5S", "CT-1187 / 1188 / 1189"),
                             ("Fitted", "500/5 A", "0.5S", "CT-6612 / 6613 / 6614")]:
    for x, v, f in zip(xs, [lab, ratio, cls, ser], [tb(22), hand, hand, hand]):
        d.text((x, y), v, font=f, fill=(15, 25, 120) if f is hand else (30, 30, 30))
    y += 46
y += 14
for k, v in [("Supply off", "09:40"), ("Meter re-energised", "10:30"), ("Seals", "TC 448812, CT 448813-15")]:
    d.text((70, y), k, font=tb(22), fill=(30, 30, 30))
    d.text((330, y), v, font=hand, fill=(15, 25, 120)); y += 46
d.text((70, y + 6), "MTD to be issued to DC and supplier.", font=hand, fill=(15, 25, 120))
d.text((70, H - 90), "Engineer: M. Doyle", font=t(22), fill=(30, 30, 30))
d.text((640, H - 90), "Customer: R. Mensah", font=t(22), fill=(30, 30, 30))
img = img.rotate(0.7, resample=Image.BICUBIC, expand=False, fillcolor=(246, 244, 238))
px = img.load()
for _ in range(9000):
    x, yy = random.randrange(W), random.randrange(H)
    g = random.randint(150, 220); px[x, yy] = (g, g, g)
img = img.filter(ImageFilter.GaussianBlur(0.5))
img.save(os.path.join(HERE, "jobsheet.png"))
print("jobsheet.png", img.size)
