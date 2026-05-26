from playwright.sync_api import sync_playwright
import csv
import time
import os
import requests


HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
}

CATEGORIES = {
    # "bikes": "https://www.EXAMPLE.com/c/mountain-bikes?ir=category%3Amountain-bikes",
    # "brakes": "https://www.EXAMPLE.com/c/bike-brakes",
    # "tires": "https://www.EXAMPLE.com/c/bike-tires",
    # "helmets": "https://www.EXAMPLE.com/c/mountain-bike-helmets",
    "locks": "https://www.rei.com/c/bike-locks"
}

def set_90_results(page):
    try:
        page.wait_for_selector("li.A98S0GFsJioAY8mtthcA", timeout=10000)

        page.locator("button", has_text="90").click()

        page.wait_for_timeout(3000)

    except Exception as e:
        print("Could not set 90 results:", e)

def download_image(url, folder, filename):
    if not url:
        return ""

    os.makedirs(folder, exist_ok=True)

    filepath = os.path.join(folder, filename)

    try:
        r = requests.get(url, headers=HEADERS, timeout=20)
        r.raise_for_status()

        with open(filepath, "wb") as f:
            f.write(r.content)

        return filepath

    except Exception as e:
        print(f"Image download failed: {url} -> {e}")
        return ""
    

def parse_price(raw_price: str) -> float:
    if not raw_price:
        return 0.0

    clean = (
        raw_price.replace("$", "")
        .replace(",", "")
        .strip()
    )

    if "-" in clean:
        clean = clean.split("-")[0].strip()

    try:
        return float(clean)
    except ValueError:
        return 0.0

def scrape_category(category, url, max_products=40):
    products = []

    with sync_playwright() as p:
        browser = p.chromium.launch(
    headless=False,
    slow_mo=100,
    args=[
        "--disable-blink-features=AutomationControlled"
    ]
)
        page = browser.new_page()

        page.goto(url, timeout=60000)
        set_90_results(page)
        page.wait_for_selector("li[data-cnstrc-item-id]", timeout=60000)

        items = page.query_selector_all("li[data-cnstrc-item-id]")
        print(f"{category}: found {len(items)} items")

        for item in items[:max_products]:
            product_id = item.get_attribute("data-cnstrc-item-id")

            brand_el = item.query_selector('span[data-ui="product-brand"]')
            title_el = item.query_selector('span[data-ui="product-title"]')
            price_el = item.query_selector('span[data-ui="full-price"]')

            attributes = {}

            attr_container = item.query_selector('div[data-ui="tile-attributes"]')
            if attr_container:
                rows = attr_container.query_selector_all("div")
                for row in rows:
                    text = row.inner_text()
                    if ":" in text:
                        key, value = text.split(":", 1)
                        attributes[key.strip()] = value.strip()

            img_el = item.query_selector("img")
            img_src = img_el.get_attribute("src") if img_el else ""

            if img_src and img_src.startswith("/"):
                img_src = "https://www.rei.com" + img_src

            image_folder = f"data/{category}/images"
            image_filename = f"{product_id}.jpg"

            local_image_path = download_image(img_src, image_folder, image_filename)
            products.append({
                "productNumber": product_id,
                "brand": brand_el.inner_text().strip() if brand_el else "",
                "name": title_el.inner_text().strip() if title_el else "",
                "price": parse_price(price_el.inner_text()) if price_el else 0,
                "category": category,
                "image_url": img_src,
                "image_local": local_image_path,
                "attributes": attributes,
                "stock": 10,
                "description": f"{title_el.inner_text().strip()}"
            })

        browser.close()
    return products

def save_to_csv(category_name, products):
    if not products:
        print(f"No products found for category: {category_name}")
        return

    folder = f"data/{category_name}"
    os.makedirs(folder, exist_ok=True)

    filename = os.path.join(folder, f"{category_name}.csv")

    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=products[0].keys())
        writer.writeheader()
        writer.writerows(products)

    print(f"Saved {len(products)} products to {filename}")

def main():
    all_products = []

    for category, url in CATEGORIES.items():
        products = scrape_category(category, url, max_products=3)
        save_to_csv(category, products)
        all_products.extend(products)
        time.sleep(5)

    print(f"Total products scraped: {len(all_products)}")


if __name__ == "__main__":
    main()