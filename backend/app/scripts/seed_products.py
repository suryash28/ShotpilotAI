from sqlalchemy import MetaData, Table, select, insert, func
from backend.app.database import engine

# Format: Product name | Price | Specifications
CATALOG = {
    "Laptops": [
        ("Acer Aspire 3", 39999, "Intel i3, 8GB RAM, 512GB SSD"),
        ("HP 15s", 45999, "Intel i5, 8GB RAM, 512GB SSD"),
        ("Dell Inspiron 15", 52999, "Intel i5, 16GB RAM, 512GB SSD"),
        ("Lenovo IdeaPad Slim 3", 47999, "Ryzen 5, 16GB RAM, 512GB SSD"),
        ("ASUS VivoBook 16", 55999, "Intel i5, 16GB RAM, 512GB SSD"),
        ("HP Pavilion Plus", 74999, "Intel i7, 16GB RAM, 1TB SSD"),
        ("Dell Vostro 3520", 49999, "Intel i5, 8GB RAM, 512GB SSD"),
        ("Lenovo ThinkBook 14", 64999, "Ryzen 7, 16GB RAM, 512GB SSD"),
        ("ASUS TUF Gaming F15", 74999, "Intel i5, RTX 3050, 16GB RAM"),
        ("Acer Nitro V", 84999, "Intel i5, RTX 4050, 16GB RAM"),
        ("Lenovo LOQ", 89999, "Intel i5, RTX 4050, 16GB RAM"),
        ("HP Victus 16", 94999, "Ryzen 7, RTX 4050, 16GB RAM"),
        ("Dell G15 Gaming", 99999, "Intel i7, RTX 4050, 16GB RAM"),
        ("ASUS ROG Strix G16", 129999, "Intel i7, RTX 4060, 16GB RAM"),
        ("Acer Swift Go 14", 79999, "Intel i7, OLED, 16GB RAM")
    ],
    "Smartphones": [
        ("Samsung Galaxy A15", 15999, "6GB RAM, 128GB storage"),
        ("Samsung Galaxy A35", 27999, "8GB RAM, 128GB storage"),
        ("Samsung Galaxy S24", 64999, "8GB RAM, 256GB storage"),
        ("Apple iPhone 13", 49999, "128GB storage"),
        ("Apple iPhone 14", 59999, "128GB storage"),
        ("Apple iPhone 15", 69999, "128GB storage"),
        ("OnePlus Nord CE 4", 24999, "8GB RAM, 128GB storage"),
        ("OnePlus 12R", 39999, "8GB RAM, 256GB storage"),
        ("Google Pixel 8", 59999, "8GB RAM, 128GB storage"),
        ("Nothing Phone 2a", 23999, "8GB RAM, 128GB storage"),
        ("Redmi Note 13", 16999, "6GB RAM, 128GB storage"),
        ("Realme 12 Pro", 25999, "8GB RAM, 128GB storage"),
        ("Motorola Edge 50", 29999, "8GB RAM, 256GB storage"),
        ("Vivo V30", 33999, "8GB RAM, 128GB storage"),
        ("OPPO Reno 11", 29999, "8GB RAM, 128GB storage")
    ],
    "Headphones & Earbuds": [
        ("Sony WH-CH520", 4999, "Wireless on-ear headphones"),
        ("Sony WH-1000XM5", 29999, "Noise cancelling headphones"),
        ("JBL Tune 770NC", 6999, "Wireless noise cancelling"),
        ("Boat Rockerz 450", 1499, "Bluetooth headphones"),
        ("Apple AirPods Pro", 24999, "Wireless noise cancelling earbuds"),
        ("Samsung Galaxy Buds 2", 8999, "Wireless earbuds"),
        ("OnePlus Buds 3", 5499, "Wireless earbuds with ANC"),
        ("Realme Buds Air 6", 3299, "Wireless earbuds"),
        ("Nothing Ear", 9999, "Wireless earbuds with ANC"),
        ("Sennheiser HD 450BT", 12999, "Wireless headphones")
    ],
    "Computer Accessories": [
        ("Logitech C270 Webcam", 2499, "720p USB webcam"),
        ("Logitech C920 Webcam", 6999, "1080p USB webcam"),
        ("SanDisk Ultra 64GB", 699, "USB 3.0 pen drive"),
        ("SanDisk Ultra 128GB", 1099, "USB 3.0 pen drive"),
        ("WD Elements 1TB", 4499, "External hard drive"),
        ("Seagate Expansion 2TB", 6499, "External hard drive"),
        ("Samsung T7 1TB", 8999, "Portable SSD"),
        ("TP-Link Archer T3U", 1499, "USB WiFi adapter"),
        ("AmazonBasics Laptop Stand", 999, "Adjustable laptop stand"),
        ("Anker USB-C Hub", 3499, "Multiport USB hub")
    ],
    "Tablets": [
        ("Apple iPad 10th Gen", 34999, "10.9 inch, 64GB"),
        ("Apple iPad Air", 59999, "11 inch, 128GB"),
        ("Samsung Galaxy Tab A9", 15999, "8.7 inch, 64GB"),
        ("Samsung Galaxy Tab S9 FE", 34999, "10.9 inch, 128GB"),
        ("Lenovo Tab M11", 17999, "11 inch, 128GB"),
        ("OnePlus Pad", 32999, "11.6 inch, 128GB"),
        ("Xiaomi Pad 6", 26999, "11 inch, 128GB"),
        ("Realme Pad 2", 19999, "11.5 inch, 128GB")
    ],
    "Smartwatches": [
        ("Apple Watch SE", 29999, "GPS smartwatch"),
        ("Apple Watch Series 9", 44999, "GPS health tracking"),
        ("Samsung Galaxy Watch 6", 24999, "AMOLED smartwatch"),
        ("Amazfit GTR 4", 16999, "GPS fitness tracking"),
        ("Noise ColorFit Pro 5", 3999, "AMOLED smartwatch"),
        ("Boat Wave Call 2", 1999, "Bluetooth calling"),
        ("Fire-Boltt Phoenix", 1799, "Bluetooth calling"),
        ("Garmin Forerunner 55", 21999, "GPS running watch")
    ],
    "Gaming Accessories": [
        ("Sony DualSense Controller", 5999, "Wireless PS5 controller"),
        ("Xbox Wireless Controller", 5499, "Bluetooth game controller"),
        ("Logitech G29", 29999, "Racing wheel and pedals"),
        ("Redgear Pro Controller", 1499, "Wireless gamepad"),
        ("Razer Kishi", 7999, "Mobile gaming controller"),
        ("HyperX Cloud Stinger", 3999, "Gaming headset"),
        ("Razer Kraken", 4999, "Wired gaming headset"),
        ("Cosmic Byte Nebula", 1999, "Wireless gamepad")
    ],
    "Televisions": [
        ("Samsung Crystal 43", 32999, "43 inch 4K Smart TV"),
        ("LG UR7500 43", 34999, "43 inch 4K Smart TV"),
        ("Sony Bravia X74L", 45999, "43 inch 4K Smart TV"),
        ("Xiaomi X Pro 55", 42999, "55 inch 4K Smart TV"),
        ("TCL C645 55", 49999, "55 inch QLED TV"),
        ("Hisense U7K 65", 79999, "65 inch 4K Mini LED TV")
    ],
    "Cameras": [
        ("Canon EOS 1500D", 44999, "24MP DSLR camera"),
        ("Canon EOS R50", 69999, "24MP mirrorless camera"),
        ("Sony Alpha A6400", 79999, "24MP mirrorless camera"),
        ("Nikon Z50", 84999, "20.9MP mirrorless camera"),
        ("GoPro Hero 12", 39999, "5.3K action camera")
    ],
    "Home Appliances": [
        ("Philips Air Fryer", 8999, "4.1 litre air fryer"),
        ("LG Microwave 20L", 7499, "20 litre microwave"),
        ("Samsung Refrigerator 183L", 17999, "Single door refrigerator"),
        ("Dyson V8 Vacuum", 29999, "Cordless vacuum cleaner"),
        ("Kent RO Purifier", 15999, "Water purifier")
    ],
    "Keyboards & Mouse": [
        ("Logitech K120", 699, "Wired keyboard"),
        ("Logitech M331", 1299, "Wireless silent mouse"),
        ("Razer DeathAdder Essential", 1999, "Gaming mouse"),
        ("Redragon K552", 3499, "Mechanical keyboard"),
        ("Keychron K2", 7999, "Wireless mechanical keyboard")
    ],
    "Speakers": [
        ("JBL Flip 6", 11999, "Portable Bluetooth speaker"),
        ("Sony SRS-XB100", 4999, "Compact Bluetooth speaker"),
        ("Boat Stone 350", 1999, "Portable wireless speaker"),
        ("Marshall Emberton II", 14999, "Bluetooth speaker"),
        ("Bose SoundLink Flex", 15999, "Water resistant Bluetooth speaker")
    ]
}

assert sum(len(items) for items in CATALOG.values()) == 100

metadata = MetaData()
metadata.reflect(
    bind=engine,
    only=["categories", "products", "product_variants", "inventory"]
)

categories = metadata.tables["categories"]
products = metadata.tables["products"]
variants = metadata.tables["product_variants"]
inventory = metadata.tables["inventory"]

with engine.begin() as conn:
    existing_names = {
        name.casefold(): product_id
        for product_id, name in conn.execute(
            select(products.c.id, products.c.name)
        )
    }

    created = 0
    skipped = 0
    variants_created = 0
    stock_created = 0

    for category_name, items in CATALOG.items():

        category_id = conn.execute(
            select(categories.c.id).where(
                func.lower(categories.c.name) == category_name.lower()
            )
        ).scalar_one_or_none()

        if category_id is None:
            result = conn.execute(
                insert(categories).values(
                    name=category_name,
                    description=f"ShopPilot {category_name} catalog"
                )
            )
            category_id = result.inserted_primary_key[0]

        for name, price, specs in items:

            if name.casefold() in existing_names:
                skipped += 1
                continue

            description = (
                f"{name}. {specs}. "
                "Demo catalog product for ShopPilot-AI testing."
            )

            result = conn.execute(
                insert(products).values(
                    name=name,
                    description=description,
                    price=price,
                    category_id=category_id,
                    image_url=None
                )
            )
            product_id = result.inserted_primary_key[0]

            sku = f"SP-DEMO-{product_id:05d}"

            result = conn.execute(
                insert(variants).values(
                    product_id=product_id,
                    variant_name="Default",
                    sku=sku,
                    price=price
                )
            )
            variant_id = result.inserted_primary_key[0]
            variants_created += 1

            conn.execute(
                insert(inventory).values(
                    product_variant_id=variant_id,
                    available_stock=25,
                    reserved_stock=0
                )
            )
            stock_created += 1

            existing_names[name.casefold()] = product_id
            created += 1

    total = conn.execute(
        select(func.count()).select_from(products)
    ).scalar_one()

    print(f"New products inserted: {created}")
    print(f"Existing products skipped: {skipped}")
    print(f"Variants inserted: {variants_created}")
    print(f"Inventory records inserted: {stock_created}")
    print(f"Total products in database: {total}")
    print("Transaction completed successfully.")
