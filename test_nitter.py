from scraper import scrape_nitter

print("Testing Nitter scraping...")
data = scrape_nitter(['Physics'])
print(f"Found {len(data)} tweets.")
if data:
    print("Sample tweet:")
    print(data[0])
else:
    print("No data found. All instances might be blocked.")
