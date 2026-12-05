import csv, json, re, sys
from pathlib import Path

AVAILABILITY = {"in stock": "InStock", "out of stock": "OutOfStock", "preorder": "PreOrder"}
src = Path(sys.argv[1])
out = src.with_name(src.stem + " json-ld")
out.mkdir()  # stops if the folder already exists: nothing is overwritten

with src.open(encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f, delimiter=";"))

for line, row in enumerate(rows, start=2):
    row = {k: (v or "").strip() for k, v in row.items()}
    price = row["price"].replace(",", ".")
    problems = [k for k in ("sku", "name", "image", "url") if not row[k]]
    if not re.fullmatch(r"\d+(\.\d+)?", price) or float(price) <= 0:
        problems.append("price must be a number above zero")
    if not re.fullmatch(r"[A-Za-z]{3}", row["currency"]):
        problems.append("currency must be a 3-letter ISO 4217 code")
    if row["availability"].lower() not in AVAILABILITY:
        problems.append("availability must be one of: " + ", ".join(AVAILABILITY))
    if problems:
        print(f"row {line} ({row['sku'] or 'no SKU'}): skipped, " + "; ".join(problems))
        continue
    product = {
        "@context": "https://schema.org",
        "@type": "Product",
        "name": row["name"],
        "image": [row["image"]],
        "sku": row["sku"],
        "offers": {
            "@type": "Offer",
            "url": row["url"],
            "price": price,
            "priceCurrency": row["currency"].upper(),
            "availability": "https://schema.org/" + AVAILABILITY[row["availability"].lower()],
        },
    }
    if row.get("brand"):
        product["brand"] = {"@type": "Brand", "name": row["brand"]}
    text = json.dumps(product, ensure_ascii=False, indent=2).replace("</", "<\\/")
    name = re.sub(r"[^\w.-]", "_", row["sku"]) + ".html"
    (out / name).write_text(f'<script type="application/ld+json">\n{text}\n</script>\n', encoding="utf-8")
    print(f"row {line} ({row['sku']}): {name}")
