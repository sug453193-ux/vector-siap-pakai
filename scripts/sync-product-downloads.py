#!/usr/bin/env python3
"""Add a product download button only when its matching ZIP exists."""
from pathlib import Path
import re
import html

PRODUCTS = Path("produk")
DOWNLOADS = Path("downloads/produk")
START = "<!-- VSP_AUTO_DOWNLOAD_START -->"
END = "<!-- VSP_AUTO_DOWNLOAD_END -->"
FORMATS = "AI · CDR · SVG · EPS · DXF · PDF · PNG"

def block(slug):
    href = "../../downloads/produk/" + html.escape(slug, quote=True) + ".zip"
    label = html.escape(slug.replace("-", " ").title())
    return f'''{START}
<section class="panel vsp-download" aria-label="Unduh paket vector">
<h2>Download Paket Lengkap</h2>
<p>Isi paket: {FORMATS}</p>
<a class="btn primary" href="{href}" download>⬇ DOWNLOAD ZIP — {label}</a>
<p class="note">Satu paket berisi file desain AI, CDR, SVG, EPS, DXF, PDF, dan PNG.</p>
</section>
{END}'''

if not PRODUCTS.exists():
    raise SystemExit("Folder produk tidak ditemukan")
changed = 0
for page in PRODUCTS.glob("*/index.html"):
    slug = page.parent.name
    original = page.read_text(encoding="utf-8")
    content = re.sub(re.escape(START) + r".*?" + re.escape(END), "", original, flags=re.S)
    archive = DOWNLOADS / f"{slug}.zip"
    if archive.is_file():
        insertion = block(slug)
        actions = re.search(r'<div class="actions">.*?</div>', content, re.S)
        if actions:
            pos = actions.end()
            content = content[:pos] + "\n" + insertion + content[pos:]
        elif "</article>" in content:
            content = content.replace("</article>", insertion + "\n</article>", 1)
        else:
            print(f"SKIP no insertion point: {page}")
            continue
    if content != original:
        page.write_text(content, encoding="utf-8")
        changed += 1
        print(f"Updated {page}: {'ZIP available' if archive.is_file() else 'button hidden'}")
print(f"Updated {changed} product pages.")
