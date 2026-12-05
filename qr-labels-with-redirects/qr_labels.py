"""One static QR code per row of a list, holding a short address on your own site, plus a _redirects file that
sends each short address to the page it stands for. Change a line of _redirects later; the printed codes stay.
Usage: py qr_labels.py <list.csv> <empty output folder> <your site, e.g. https://shop.example> [code width in mm]
The list needs a SKU column and a Care page column (the page each code should open)."""
import csv
import sys
from pathlib import Path

import cv2
from PIL import Image

source, out, site = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3].rstrip("/")
width_mm = float(sys.argv[4]) if len(sys.argv) > 4 else 15.0
DPI = 600

params = cv2.QRCodeEncoder_Params()
params.correction_level = cv2.QRCodeEncoder_CORRECT_LEVEL_M             # M: about 15% can be damaged
encoder, decoder = cv2.QRCodeEncoder.create(params), cv2.QRCodeDetector()


def make(text):
    """The code as a picture for width_mm at DPI, with the standard 4-module quiet zone."""
    code = encoder.encode(text)                                          # 1 pixel per module, 2-module margin
    code = cv2.copyMakeBorder(code, 2, 2, 2, 2, cv2.BORDER_CONSTANT, value=255)
    modules = code.shape[0]
    scale = max(1, int(width_mm / 25.4 * DPI // modules))
    picture = cv2.resize(code, None, fx=scale, fy=scale, interpolation=cv2.INTER_NEAREST)
    return picture, modules - 8, modules * scale / DPI * 25.4 / modules  # picture, symbol modules, mm per module


out.mkdir(parents=True, exist_ok=True)
redirects = []
with source.open(encoding="utf-8-sig", newline="") as f:
    for row in csv.DictReader(f):
        short = f"{site}/go/{row['SKU']}"
        picture, modules, module_mm = make(short)
        Image.fromarray(picture).save(out / f"{row['SKU']}.png", dpi=(DPI, DPI))
        read, _, _ = decoder.detectAndDecode(picture)                    # read it back before printing
        _, long_modules, long_mm = make(row["Care page"])                 # the same page as a direct link
        print(f"{row['SKU']}: {short} -> version {(modules - 17) // 4}, {module_mm:.2f} mm modules, "
              f"reads back {'the same' if read == short else 'DIFFERENT: ' + repr(read)}; the direct link would be "
              f"version {(long_modules - 17) // 4}, {long_mm:.2f} mm modules")
        redirects.append(f"/go/{row['SKU']} {row['Care page']} 302")
(out / "_redirects").write_text("\n".join(redirects) + "\n", encoding="utf-8")
print(f"_redirects: {len(redirects)} lines")
