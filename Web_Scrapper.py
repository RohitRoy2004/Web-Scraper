import time
import csv
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# --------------------------
# CONFIG
SEARCH_QUERY = "laptop"   # change this to your search term
OUTPUT_FILE = "amazon_products.csv"
PAGES = 2   # how many pages to scrape
# --------------------------

# Setup Selenium
options = webdriver.ChromeOptions()
options.add_argument("--headless")        # run without opening browser
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("user-agent=Mozilla/5.0")

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

products = []

for page in range(1, PAGES + 1):
    url = f"https://www.amazon.in/s?k={SEARCH_QUERY}&page={page}"
    driver.get(url)
    time.sleep(3)  # let page load

    soup = BeautifulSoup(driver.page_source, "html.parser")
    results = soup.find_all("div", {"data-component-type": "s-search-result"})

    for item in results:
        try:
            # Product Title
            title = item.h2.text.strip() if item.h2 else "N/A"

            # Product Link (safe check)
            link_tag = item.h2.a if (item.h2 and item.h2.a) else None
            link = "https://www.amazon.in" + link_tag['href'] if link_tag else "N/A"

            # Price
            price = item.find("span", "a-price-whole")
            price = price.text.strip().replace(",", "") if price else "N/A"

            # Rating
            rating = item.find("span", "a-icon-alt")
            rating = rating.text.strip() if rating else "N/A"

            products.append([title, price, rating, link])

        except Exception as e:
            print(f"⚠ Skipping one item due to error: {e}")
            continue

# Save to CSV
with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["Name", "Price", "Rating", "Link"])
    writer.writerows(products)

driver.quit()

print(f"✅ Scraping finished. Data saved to {OUTPUT_FILE}")
