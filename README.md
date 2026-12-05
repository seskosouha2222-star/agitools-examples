# AGI TOOLS guide examples

Small, runnable examples from the guides on [agitools.app](https://agitools.app/guides/). Each folder holds the
script and the sample data from one guide, so you can run the exact commands and get the output the guide shows.

- Every name, address, SKU and order in the samples is invented. `shop.example` and `linden-garden.example` are
  reserved example domains.
- No AGI TOOLS app code is here. The examples use Python, PowerShell and well-known libraries only.
- Tested on Windows 11 with Python 3.11 and Windows PowerShell 5.1.

| Folder | Guide | What it shows |
|---|---|---|
| [`yaml-norway-problem`](yaml-norway-problem/) | [YAML Norway problem: why NO becomes false](https://agitools.app/guides/yaml-norway-problem-no-becomes-false/) | Lists the unquoted values a YAML 1.1 reader (PyYAML) reads differently from a YAML 1.2 reader |
| [`product-json-ld-from-csv`](product-json-ld-from-csv/) | [How to generate Product structured data (JSON-LD) from a CSV file](https://agitools.app/guides/product-json-ld-from-csv/) | One `Product` JSON-LD block per CSV row, with rows that would be invalid skipped and named |
| [`qr-labels-with-redirects`](qr-labels-with-redirects/) | [Static vs dynamic QR codes for printed labels](https://agitools.app/guides/static-vs-dynamic-qr-codes-printed-labels/) | Static QR codes that hold a short address on your own site, plus a `_redirects` file you can change later |
| [`csv-excel-traps`](csv-excel-traps/) | [How to clean a CSV file offline, without uploading it](https://agitools.app/guides/clean-csv-offline-windows/) | Finds the cells Excel would change on open: long IDs, leading zeros, dates, scientific notation, formulas |

## Setup

```powershell
py -3 -m pip install pyyaml opencv-python pillow
```

`-I` in the commands below runs Python in isolated mode, so it ignores environment variables and the current folder's
modules.

## yaml-norway-problem

```powershell
py -3 -I yaml_traps.py booking-settings.yaml
```

```
line 3: NO  YAML 1.2: str 'NO'  YAML 1.1 (PyYAML): bool False
line 4: NO  YAML 1.2: str 'NO'  YAML 1.1 (PyYAML): bool False
line 6: 9:30  YAML 1.2: str '9:30'  YAML 1.1 (PyYAML): int 570
line 7: 17:45  YAML 1.2: str '17:45'  YAML 1.1 (PyYAML): int 1065
line 8: 2027-04-01  YAML 1.2: str '2027-04-01'  YAML 1.1 (PyYAML): timestamp datetime.date(2027, 4, 1)
line 9: 0150  YAML 1.2: int 150  YAML 1.1 (PyYAML): int 104
line 10: 010  YAML 1.2: int 10  YAML 1.1 (PyYAML): int 8
line 11: on  YAML 1.2: str 'on'  YAML 1.1 (PyYAML): bool True
line 12: yes  YAML 1.2: str 'yes'  YAML 1.1 (PyYAML): bool True
9 value(s) read differently
```

The quoted copy reads the same in both:

```powershell
py -3 -I yaml_traps.py "booking-settings (quoted).yaml"
```

```
0 value(s) read differently
```

## product-json-ld-from-csv

```powershell
py -3 -I products_to_jsonld.py products.csv
```

```
row 2 (HL-100): HL-100.html
row 3 (HL-101): HL-101.html
row 4 (HL-102): skipped, price must be a number above zero
```

The script writes into a new folder `products json-ld` next to the CSV and stops if that folder already exists, so
nothing is overwritten. Delete the folder to run it again. Row 3's price `18,90` (decimal comma) comes out as
`"price": "18.90"`.

## qr-labels-with-redirects

```powershell
py -3 -I qr_labels.py "plant labels.csv" labels https://linden-garden.example 15
```

```
LG-0412: https://linden-garden.example/go/LG-0412 -> version 3, 0.38 mm modules, reads back the same; the direct link would be version 8, 0.25 mm modules
...
_redirects: 6 lines
```

`labels` must not exist yet. It receives one PNG per row (600 dpi, 15 mm wide) and a `_redirects` file in the format
Cloudflare Pages and Netlify read:

```
/go/LG-0412 https://linden-garden.example/plants/care-guides/lavandula-angustifolia-hidcote?utm_source=plant-label&utm_medium=print&utm_campaign=spring-2027 302
```

Each code is decoded again after it is drawn, and the script says whether it reads back the same.

## csv-excel-traps

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\check-csv.ps1
```

```
Row Column   Value              Why
--- ------   -----              ---
  2 order_id 400000000000123456 over 15 digits: the end would become zeros
  2 phone    +16175550123       starts like a formula
  2 zip      02134              leading zero would be dropped
  2 sku      MARCH1             letters then a number: may become a date
  3 note     @home delivery     starts like a formula
  4 sku      1E5                digits around E: read as scientific notation
```

Pass `-file <path>` to check your own CSV. The script only reads the file.

## Licence

MIT, see [LICENSE](LICENSE). The sample data is invented and free to reuse.
