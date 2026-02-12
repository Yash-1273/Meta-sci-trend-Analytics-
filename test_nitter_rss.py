import requests
import feedparser

def test_rss():
    instance = "https://nitter.privacydev.net"
    query = "Physics"
    url = f"{instance}/search/rss?f=tweets&q={query}"
    
    print(f"Testing RSS: {url}")
    try:
        response = requests.get(url, timeout=10)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            feed = feedparser.parse(response.content)
            print(f"Entries found: {len(feed.entries)}")
            if feed.entries:
                print("Sample Entry:")
                print(feed.entries[0].title)
                print(feed.entries[0].published)
        else:
            print("RSS failed.")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_rss()
