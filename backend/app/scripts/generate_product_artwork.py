"""Create local, product-specific SVG artwork for every catalog item.

Run from the repository root with:
    python -m backend.app.scripts.generate_product_artwork

The generated files are safe, self-contained vector illustrations.  They do
not rely on third-party image URLs, so a bad or shared catalog URL cannot make
a microwave look like clothing.
"""

import hashlib
import html
import os
import re
import sqlite3
import unicodedata
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
DATABASE = ROOT / "backend" / "data" / "shoppilot.db"
OUTPUT = Path(os.environ.get(
    "SHOPPILOT_PRODUCT_ARTWORK_DIR",
    ROOT / "frontend-react" / "public" / "product-images",
))


def product_kind(name: str, description: str = "") -> str:
    """Classify from the product name first; category text never overrides it."""
    text = f"{name} {description}".casefold()
    rules = (
        (("microwave",), "microwave"),
        (("washing machine", "washer"), "washer"),
        (("refrigerator", "fridge"), "fridge"),
        (("air fryer",), "air-fryer"),
        (("vacuum",), "vacuum"),
        (("purifier",), "purifier"),
        (("air conditioner",), "air-conditioner"),
        (("laptop stand", "cooling stand", "laptop desk", "headset stand", "shoe rack", "storage basket"), "furniture"),
        (("laptop backpack", "laptop sleeve", "carry case"), "bag"),
        (("laptop", "notebook", "chromebook"), "laptop"),
        (("smartphone", "mobile phone", "iphone", "phone"), "phone"),
        (("tablet", "ipad", "galaxy tab"), "tablet"),
        (("earbud", "airpod", "earphone"), "earbuds"),
        (("headphone", "headset"), "headphones"),
        (("television", "smart tv", " tv"), "television"),
        (("monitor", "computer screen"), "monitor"),
        (("camera", "dslr", "mirrorless", "gopro"), "camera"),
        (("smartwatch", "smart watch", "watch"), "watch"),
        (("keyboard",), "keyboard"),
        (("mouse", "mice"), "mouse"),
        (("controller", "gamepad", "console", "game capture"), "controller"),
        (("racing wheel",), "racing-wheel"),
        (("speaker", "soundbar"), "speaker"),
        (("webcam",), "webcam"),
        (("hard drive", "portable ssd", "storage drive", "pen drive", "flash drive"), "storage"),
        (("wifi adapter", "gaming adapter", "ethernet adapter", "usb-c hub"), "adapter"),
        (("router",), "router"),
        (("backpack", "bag", "tote", "pouch", "wallet", "sleeve", "carry case"), "bag"),
        (("sunglasses", "eyewear", "glasses"), "glasses"),
        (("necklace", "earrings", "pendant", "jewelry"), "jewelry"),
        (("belt",), "belt"),
        (("scarf",), "scarf"),
        (("umbrella",), "umbrella"),
        (("cap",), "cap"),
        (("shoe", "sneaker", "footwear"), "shoe"),
        (("trouser", "pants", "jeans", "leggings", "shorts"), "pants"),
        (("dress", "kurta", "cardigan", "jacket", "sweatshirt", "hoodie"), "dress"),
        (("shirt", "t-shirt", "tshirt", "polo", "tee", "top"), "shirt"),
        (("bedsheet", "towel", "curtain", "door mat", "blanket", "desk mat", "mouse pad"), "textile"),
        (("pillow", "cushion"), "cushion"),
        (("lamp", "light"), "lamp"),
        (("plant", "planter", "vase"), "plant"),
        (("clock",), "clock"),
        (("cookware", "pan", "pot", "kettle", "plate", "jar", "bottle", "tray", "container"), "cookware"),
        (("desk", "stand", "rack", "basket", "furniture"), "furniture"),
    )
    for needles, kind in rules:
        if any(needle in text for needle in needles):
            return kind
    return "box"


def product_slug(name: str) -> str:
    normalized = unicodedata.normalize("NFKD", name)
    ascii_name = normalized.encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"[^a-z0-9]+", "-", ascii_name).strip("-") or "product"


def artwork(kind: str, name: str, product_id: int) -> str:
    digest = hashlib.sha256(f"{product_id}:{name}".encode()).hexdigest()
    hue = int(digest[:4], 16) % 360
    color = f"hsl({hue} 66% 48%)"
    pale = f"hsl({hue} 72% 86%)"
    dark = f"hsl({hue} 38% 23%)"
    # Each appliance and common device has a distinct, unmistakable silhouette.
    shapes = {
        "microwave": '<rect x="96" y="118" width="288" height="176" rx="20"/><rect x="116" y="140" width="195" height="130" rx="10" fill="{pale}"/><rect x="326" y="139" width="39" height="18" rx="5" fill="{dark}"/><circle cx="345" cy="183" r="10" fill="{pale}"/><circle cx="345" cy="222" r="10" fill="{pale}"/><path d="M140 311h200"/>',
        "washer": '<rect x="139" y="54" width="202" height="296" rx="24"/><rect x="160" y="77" width="160" height="49" rx="10" fill="{pale}"/><circle cx="240" cy="237" r="80" fill="{dark}"/><circle cx="240" cy="237" r="61" fill="{pale}"/>',
        "fridge": '<rect x="151" y="48" width="178" height="306" rx="20"/><path d="M151 179h178M299 100v52m0 57v67"/>',
        "air-fryer": '<rect x="155" y="76" width="170" height="264" rx="34"/><rect x="177" y="110" width="126" height="102" rx="18" fill="{pale}"/><path d="M178 242h124v59H178z" fill="{dark}"/><circle cx="207" cy="271" r="10" fill="{pale}"/><circle cx="240" cy="271" r="10" fill="{pale}"/><circle cx="273" cy="271" r="10" fill="{pale}"/>',
        "vacuum": '<path d="M124 276h181l-33 48H155z"/><path d="M239 272 291 94q8-24 30-16t14 32l-50 172"/><circle cx="180" cy="334" r="17" fill="{dark}"/><circle cx="270" cy="334" r="17" fill="{dark}"/><path d="M286 110h83"/>',
        "purifier": '<rect x="158" y="60" width="164" height="292" rx="36"/><path d="M195 114h90m-90 23h90"/><circle cx="240" cy="207" r="49" fill="{pale}"/><path d="M240 175v64m-32-32h64"/>',
        "air-conditioner": '<rect x="80" y="122" width="320" height="150" rx="27"/><path d="M111 222q126 45 258 0M120 242l-26 48m99-40-15 54m119-54 15 54m58-62 26 48"/>',
        "laptop": '<rect x="118" y="65" width="244" height="183" rx="15"/><rect x="131" y="79" width="218" height="151" rx="8" fill="{pale}"/><path d="M77 268h326l-32 41H109z"/>',
        "phone": '<rect x="165" y="48" width="150" height="304" rx="30"/><rect x="178" y="66" width="124" height="267" rx="21" fill="{pale}"/><circle cx="196" cy="91" r="8" fill="{dark}"/><circle cx="219" cy="91" r="8" fill="{dark}"/>',
        "tablet": '<rect x="114" y="45" width="252" height="310" rx="25"/><rect x="128" y="61" width="224" height="274" rx="14" fill="{pale}"/><circle cx="240" cy="344" r="5" fill="{dark}"/>',
        "keyboard": '<rect x="72" y="126" width="336" height="157" rx="19"/><g fill="{pale}" stroke="none">{keys}</g>',
        "mouse": '<path d="M240 67c73 0 110 57 110 130v35c0 71-43 111-110 111s-110-40-110-111v-35c0-73 37-130 110-130z"/><path d="M240 73v100"/><rect x="224" y="95" width="32" height="39" rx="12" fill="{pale}"/>',
        "headphones": '<path d="M117 217v-47a123 123 0 0 1 246 0v47" fill="none" stroke-width="24"/><rect x="91" y="193" width="72" height="128" rx="25"/><rect x="317" y="193" width="72" height="128" rx="25"/>',
        "earbuds": '<rect x="111" y="197" width="258" height="138" rx="42"/><path d="M170 225v-74q0-41 38-41t38 41v74m28 0v-74q0-41 38-41t38 41v74"/><circle cx="208" cy="221" r="24" fill="{pale}"/><circle cx="312" cy="221" r="24" fill="{pale}"/>',
        "television": '<rect x="73" y="60" width="334" height="232" rx="20"/><rect x="90" y="77" width="300" height="198" rx="10" fill="{pale}"/><path d="M240 293v43m-74 0h148"/>',
        "monitor": '<rect x="78" y="65" width="324" height="220" rx="18"/><rect x="94" y="81" width="292" height="186" rx="10" fill="{pale}"/><path d="M240 286v47m-71 0h142"/>',
        "camera": '<path d="M87 125h83l24-40h92l24 40h83v185H87z"/><circle cx="240" cy="220" r="73" fill="{dark}"/><circle cx="240" cy="220" r="48" fill="{pale}"/><circle cx="339" cy="157" r="10" fill="{pale}"/>',
        "watch": '<path d="M194 43h92l25 69v176l-25 69h-92l-25-69V112z"/><rect x="146" y="107" width="188" height="186" rx="42" fill="{pale}"/><circle cx="240" cy="200" r="49" fill="{dark}"/><path d="M240 166v36l29 18" fill="none"/>',
        "controller": '<path d="M125 140h230c45 0 75 39 82 90l12 80c6 42-39 60-66 30l-57-61H174l-57 61c-27 30-72 12-66-30l12-80c7-51 37-90 62-90z"/><path d="M145 202v66m-33-33h66"/><circle cx="324" cy="210" r="11" fill="{pale}"/><circle cx="354" cy="246" r="11" fill="{pale}"/>',
        "speaker": '<rect x="153" y="49" width="174" height="302" rx="33"/><circle cx="240" cy="155" r="52" fill="{pale}"/><circle cx="240" cy="155" r="26" fill="{dark}"/><circle cx="240" cy="270" r="39" fill="{pale}"/>',
        "webcam": '<rect x="141" y="116" width="198" height="139" rx="54"/><circle cx="240" cy="185" r="52" fill="{dark}"/><circle cx="240" cy="185" r="30" fill="{pale}"/><path d="M240 255v52m-64 0h128"/>',
        "storage": '<rect x="122" y="67" width="236" height="270" rx="28"/><rect x="144" y="91" width="192" height="180" rx="17" fill="{pale}"/><circle cx="240" cy="301" r="9" fill="{pale}"/>',
        "adapter": '<rect x="144" y="105" width="192" height="190" rx="26"/><path d="M177 145v42m36-42v42m36-42v42m36-42v42m-108 71h108"/><path d="M144 196H93v38h51m192-38h51v38h-51"/>',
        "router": '<path d="M126 167h228v137H126z"/><path d="M170 167 142 72m168 95 28-95"/><circle cx="179" cy="235" r="8" fill="{pale}"/><circle cx="214" cy="235" r="8" fill="{pale}"/><circle cx="249" cy="235" r="8" fill="{pale}"/><circle cx="284" cy="235" r="8" fill="{pale}"/>',
        "racing-wheel": '<circle cx="240" cy="197" r="117" fill="none" stroke-width="28"/><circle cx="240" cy="197" r="48"/><path d="M240 245v83m-77 0h154M125 196h71m88 0h71"/>',
        "shirt": '<path d="m174 79 66 40 66-40 77 44-43 62-38-18v157H160V167l-38 18-43-62z"/><path d="m201 97 39 44 39-44" fill="none" stroke="{pale}" stroke-width="12"/>',
        "pants": '<path d="M143 69h194l-11 99 32 160H251l-18-138-18 138H122l32-160z"/><path d="M143 111h194m-97 0v72" fill="none" stroke="{pale}" stroke-width="9"/>',
        "dress": '<path d="m194 66 46 28 46-28 68 38-44 58-31-15 60 177H141l60-177-31 15-44-58z"/><path d="m194 66 46 57 46-57" fill="none" stroke="{pale}" stroke-width="11"/>',
        "shoe": '<path d="M83 235c60 4 98-23 122-80l54 28c27 46 59 61 107 68 29 4 45 29 40 59H90c-22-20-25-49-7-75z"/><path d="M94 277h292" fill="none" stroke="{pale}" stroke-width="10"/>',
        "bag": '<path d="M113 142h254l20 185H93z"/><path d="M171 146v-26a69 69 0 0 1 138 0v26" fill="none" stroke-width="16"/><rect x="136" y="183" width="208" height="83" rx="12" fill="{pale}"/>',
        "glasses": '<rect x="71" y="130" width="144" height="115" rx="42"/><rect x="265" y="130" width="144" height="115" rx="42"/><path d="M215 174q25-22 50 0M71 169l-32-14m370 14 32-14"/>',
        "jewelry": '<path d="M129 76c-12 152 28 226 111 257 83-31 123-105 111-257" fill="none" stroke-width="12"/><path d="m240 251 46 46-46 46-46-46z" fill="{pale}"/>',
        "belt": '<rect x="68" y="158" width="344" height="78" rx="35"/><rect x="192" y="130" width="96" height="134" rx="16" fill="{pale}"/><rect x="214" y="151" width="52" height="92" rx="9" fill="{dark}"/>',
        "scarf": '<path d="M130 68h99v208l-52 74-54-40 39-52V68zm121 0h99v190l40 52-54 40-52-74V68z"/><path d="M130 119h99m22 0h99" fill="none" stroke="{pale}" stroke-width="15"/>',
        "umbrella": '<path d="M66 194a174 174 0 0 1 348 0c-39-34-77-34-116 0-39-34-77-34-116 0-39-34-77-34-116 0z"/><path d="M240 194v117a42 42 0 0 0 84 0" fill="none" stroke-width="13"/>',
        "cap": '<path d="M99 241c5-98 65-157 140-157 84 0 135 61 139 145-79-26-198-23-279 12z"/><path d="M99 241c88-38 207-39 279-12 43 16 40 55 5 67-81-23-191-19-276 12-33-10-37-42-8-67z" fill="{pale}"/>',
        "textile": '<path d="m98 119 49-42h210l43 47-47 42v144l-51 43H91l42-50V160z"/><path d="M148 78v215m208-169v169m-215-102h215m-215 51h215" fill="none" stroke="{pale}" stroke-width="9"/>',
        "cushion": '<rect x="101" y="82" width="278" height="246" rx="49"/><path d="M137 117c55 37 151 37 206 0v177c-55-37-151-37-206 0z" fill="{pale}" stroke="none"/>',
        "lamp": '<path d="m138 110 204 0-43 99H181z"/><path d="M240 209v93m-81 20h162" fill="none" stroke-width="15"/><ellipse cx="240" cy="322" rx="95" ry="20" fill="{pale}"/>',
        "plant": '<path d="M159 214h162l-17 120H176z"/><path d="M240 218V96m0 85c-69 3-83-48-82-87 57 0 82 25 82 87zm1-29c64-4 86-46 87-88-57 2-83 24-87 88z" fill="{pale}"/>',
        "clock": '<circle cx="240" cy="200" r="145"/><circle cx="240" cy="200" r="119" fill="{pale}"/><path d="M240 200v-72m0 72 62 41"/>',
        "cookware": '<path d="M105 148h228a22 22 0 0 1 22 22v110a84 84 0 0 1-84 84H167a84 84 0 0 1-84-84V170a22 22 0 0 1 22-22z"/><path d="M355 177h65v45h-65M157 126a83 83 0 0 1 166 0" fill="none"/>',
        "furniture": '<path d="M78 148h324v46H78z"/><path d="M111 194v146m258-146v146" stroke-width="18"/><path d="M139 148v-45a32 32 0 0 1 64 0v45m72 0v-45a32 32 0 0 1 64 0v45" fill="{pale}"/>',
        "box": '<rect x="115" y="83" width="250" height="250" rx="35"/><path d="M143 112h194v145H143z" fill="{pale}"/><path d="M165 288h150"/>',
    }
    keys = "".join(
        f'<rect x="{91 + (i % 10) * 29}" y="{145 + (i // 10) * 35}" width="19" height="20" rx="4"/>'
        for i in range(30)
    )
    shape = shapes.get(kind, shapes["box"]).format(color=color, pale=pale, dark=dark, keys=keys)
    title = html.escape(name)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 400" role="img" aria-labelledby="title">
<title id="title">{title}</title><defs><linearGradient id="bg" x2="1" y2="1"><stop stop-color="{pale}"/><stop offset="1" stop-color="#fff"/></linearGradient><filter id="shadow" x="-.3" y="-.3" width="1.6" height="1.8"><feDropShadow dx="0" dy="12" stdDeviation="10" flood-color="{dark}" flood-opacity=".18"/></filter></defs>
<rect width="480" height="400" rx="26" fill="url(#bg)"/><ellipse cx="240" cy="351" rx="157" ry="19" fill="{dark}" opacity=".12"/><g filter="url(#shadow)" fill="{color}" stroke="{dark}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round">{shape}</g></svg>'''


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    if not DATABASE.exists():
        raise FileNotFoundError(f"Product catalog database not found: {DATABASE}")
    with sqlite3.connect(DATABASE) as connection:
        products = connection.execute(
            "SELECT id, name, COALESCE(description, '') FROM products ORDER BY id"
        ).fetchall()
    # Remove only old generated product illustrations, not other public assets.
    for old_art in OUTPUT.glob("product-*.svg"):
        old_art.unlink()
    for product_id, name, description in products:
        kind = product_kind(name, description)
        (OUTPUT / f"product-{product_slug(name)}.svg").write_text(
            artwork(kind, name, product_id), encoding="utf-8"
        )
    print(f"Generated {len(products)} product-specific SVG images in {OUTPUT}")


if __name__ == "__main__":
    main()
