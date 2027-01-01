#!/usr/bin/env python3
"""Update VSP's image sitemap from the static product catalog.

The script runs at build time in GitHub Actions. It does not add runtime API
requests to the public website and never renames or modifies image assets.
"""
from pathlib import Path
from urllib.parse import unquote
import json
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://sug453193-ux.github.io/vector-siap-pakai/"
SITEMAP = ROOT / "sitemap.xml"
CATALOG = ROOT / "assets" / "catalog.json"
FREE_MANIFEST = ROOT / "gratis" / "files.json"

NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
IMAGE_NS = "http://www.google.com/schemas/sitemap-image/1.1"
ET.register_namespace("", NS)
ET.register_namespace("image", IMAGE_NS)

CATEGORY_PAGES = {
    "Circle_lingkaran_kaligrafi_asma_Allah_Muhammad": "circle-kaligrafi-asma-allah-muhammad/",
    "desain-mihrab": "desain-mihrab-islami/",
    "kaligrafi-arab": "kaligrafi-arab-vector/",
    "Ornamen_Islami_dan_Swirl_Daun": "ornamen-islami-swirl-daun-vector/",
    "Vector_Cutting_Stiker_dan_Sandblast_Siap_Pakai": "vector-cutting-sticker-sandblast/",
}

def tag(name):
    return f"{{{NS}}}{name}"

def image_tag(name):
    return f"{{{IMAGE_NS}}}{name}"

def absolute(path):
    return BASE + str(path).lstrip("/")

def asset_exists(image_path):
    # Catalog URLs are percent-encoded for browsers; decode them before
    # checking the corresponding on-disk filename (which may contain spaces,
    # commas, or Unicode characters).
    local_path = unquote(str(image_path)).lstrip("/")
    return (ROOT / local_path).is_file()

def add_image(url_node, image_url, title):
    existing = {
        loc.text
        for image in url_node.findall(image_tag("image"))
        for loc in image.findall(image_tag("loc"))
        if loc.text
    }
    if image_url in existing:
        return False
    image = ET.SubElement(url_node, image_tag("image"))
    ET.SubElement(image, image_tag("loc")).text = image_url
    ET.SubElement(image, image_tag("title")).text = title[:200]
    return True

def main():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    tree = ET.parse(SITEMAP)
    urlset = tree.getroot()

    pages = {}
    for url_node in urlset.findall(tag("url")):
        loc = url_node.find(tag("loc"))
        if loc is not None and loc.text:
            pages[loc.text] = url_node

    # Free-download images belong to the free collection page, not the homepage.
    # Older sitemap entries placed them under the homepage, so remove those stale associations.
    home_node = pages.get(absolute(""))
    if home_node is not None:
        for image in list(home_node.findall(image_tag("image"))):
            image_loc = image.find(image_tag("loc"))
            if image_loc is not None and image_loc.text and "/gratis/" in image_loc.text:
                home_node.remove(image)

    added_category = 0
    added_product = 0
    added_free = 0
    missing_files = []

    # Category pages receive the exact lightweight WebP previews shown in
    # their HTML galleries. These are the images visitors actually see.
    for category_id, page_path in CATEGORY_PAGES.items():
        category_url = absolute(page_path)
        url_node = pages.get(category_url)
        if url_node is None:
            url_node = ET.SubElement(urlset, tag("url"))
            ET.SubElement(url_node, tag("loc")).text = category_url
            pages[category_url] = url_node

        products = [p for p in catalog.get("products", []) if p.get("category") == category_id]
        for product in products:
            preview = product.get("previewUrl") or product.get("largePreviewUrl") or product.get("url")
            if not preview:
                continue
            if not asset_exists(preview):
                missing_files.append(preview)
                continue
            title = f"{product.get('label') or product.get('name', 'Desain vector')} | {category_id.replace('_', ' ')} — VSP"
            if add_image(url_node, absolute(preview), title):
                added_category += 1

    # Each product detail page receives its full-size WebP preview.
    for product in catalog.get("products", []):
        name = product.get("name", "")
        slug = Path(name).stem
        if not slug:
            continue
        page_url = absolute(f"produk/{slug}/")
        url_node = pages.get(page_url)
        if url_node is None:
            url_node = ET.SubElement(urlset, tag("url"))
            ET.SubElement(url_node, tag("loc")).text = page_url
            pages[page_url] = url_node

        image_path = product.get("largePreviewUrl") or product.get("previewUrl") or product.get("url")
        if not image_path:
            continue
        if not asset_exists(image_path):
            missing_files.append(image_path)
            continue
        title = f"{product.get('label') or Path(name).stem.replace('-', ' ')} — Vector Siap Pakai"
        if add_image(url_node, absolute(image_path), title):
            added_product += 1

    # Add one optimized preview for each free-download image to the free collection page.
    free_manifest = json.loads(FREE_MANIFEST.read_text(encoding="utf-8"))
    free_url = absolute("gratis/")
    free_node = pages.get(free_url)
    if free_node is None:
        free_node = ET.SubElement(urlset, tag("url"))
        ET.SubElement(free_node, tag("loc")).text = free_url
        pages[free_url] = free_node

    for item in free_manifest.get("files", []):
        path = item.get("path", "")
        if not path.lower().endswith(".preview.webp"):
            continue
        if not asset_exists(path):
            missing_files.append(path)
            continue
        title = f"{Path(path).name.replace('.preview.webp', '').replace('-', ' ')} — {item.get('category', 'Vector gratis')} | VSP"
        if add_image(free_node, absolute(path), title):
            added_free += 1

    if missing_files:
        raise SystemExit("Image sitemap stopped; catalog references missing files:\n" + "\n".join(sorted(set(missing_files))))

    ET.indent(tree, space="  ")
    tree.write(SITEMAP, encoding="UTF-8", xml_declaration=True)
    total_images = sum(len(node.findall(f"{image_tag('image')}")) for node in urlset.findall(tag("url")))
    print(f"Image sitemap updated: +{added_category} category previews, +{added_product} product images, +{added_free} free previews; {total_images} total image entries across {len(pages)} pages.")

if __name__ == "__main__":
    main()
