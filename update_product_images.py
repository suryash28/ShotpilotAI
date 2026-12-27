
import sqlite3

DB_PATH = "/app/backend/data/shoppilot.db"

product_images = {
    "HP Pavilion 15": "https://www.laptoparena.net/images/HP_Pavilion_15_Laptop_800R2EA_image_1.jpg",

    "Lenovo IdeaPad Slim 5": "https://cdn.jiostore.online/v2/jmd-asp/jdprod/wrkr/products/pictures/item/free/original/huE4ByWPr_-lenovo-83bg000din-laptop-494421477-i-1-1200wx1200h.jpeg",

    "ASUS VivoBook 15": "https://dlcdnwebimgs.asus.com/gain/188aa5ca-9722-42d4-941d-5c6e1c1abf63/",

    "Samsung Galaxy S24": "https://images.samsung.com/is/image/samsung/assets/ph/smartphones/galaxy-s24/buy/S24-Color-Amber_Yellow_MO_0527_final.jpg?imbypass=true",

    "OnePlus Nord 4": "https://www.teltarif.de/img/arch/2024/kw29/oneplus-nord-4-neuvorstellung-preis-release-metall-1og.jpg",

    "Redmi Note 14 Pro": "https://chobs.mistoremx.com/images/202502/goods_img/1708_P_1739395077192.png",

    "Sony WH-1000XM5": "https://www.sony.co.th/image/942609f36382af7dd7b2cb9a10f541ec?fmt=png-alpha&wid=660",

    "JBL Tune 770NC": "https://cdn11.bigcommerce.com/s-sp9oc95xrw/images/stencil/1280x1280/products/19019/71234/1__05300.1701191481.jpg?c=2",

    "Logitech K380 Keyboard": "https://www.ergostyle.co.nz/cdn/shop/products/k380-grey-gallery-01-ori.png?v=1662946391&width=1600",

    "Logitech M331 Mouse": "https://shop.personalcomputers.mv/web/image/product.template/60958/image_1024?unique=edf0b40",

    "LG 24MP60G Monitor": "https://www.lg.com/content/dam/channel/wcms/id/images/monitor/24mp60g-b_ati_eain_id_c/24MP60G-B_ATI_EAIN_ID_C-450x450.jpg",

    "Samsung 24-inch Monitor": "https://smadshop.md/image/cache/product/kompyuternaya-tehnika/monitory/samsung/monitor-samsung-ls24f330eauxen-black-750x750.jpg",
}

connection = sqlite3.connect(DB_PATH)
cursor = connection.cursor()

for name, image_url in product_images.items():
    cursor.execute(
        "UPDATE products SET image_url = ? WHERE name = ?",
        (image_url, name)
    )
    print(f"{name}: {cursor.rowcount} row updated")

connection.commit()

print("\n--- UPDATED PRODUCT IMAGES ---")

for row in cursor.execute(
    "SELECT name, image_url FROM products ORDER BY id"
):
    print(row[0], "->", row[1])

connection.close()
print("\nProduct image update completed!")
