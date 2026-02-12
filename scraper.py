import requests
from bs4 import BeautifulSoup
import datetime
import time

def scrape_reddit(pages=5):
    """
    Scrapes 'r/science', 'r/Futurology', 'r/technology', 'r/Physics', 'r/chemistry'
    for titles containing breakthrough keywords.
    """
    subreddits = ['r/science', 'r/Futurology', 'r/technology', 'r/Physics', 'r/chemistry']
    # Broader keywords to catch more relevant hype
    keywords = ['Physics', 'Chemistry', 'Superconductor', 'Perovskite', 'Battery', 'Quantum', 'Fusion', 'AI', 'Material']
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    
    data = []
    
    for sub in subreddits:
        base_url = f"https://www.reddit.com/{sub}"
        
        # Taking fewer pages per sub to keep it fast
        pages_per_sub = 2 
        after = None
        
        print(f"Scraping {sub}...")
        
        for _ in range(pages_per_sub):
            url = f"{base_url}.json?limit=25" # Using JSON endpoint
            if after:
                url += f"&after={after}"
                
            try:
                response = requests.get(url, headers=headers, timeout=10)
                if response.status_code != 200:
                    print(f"Failed to fetch {sub}: {response.status_code}")
                    break
                    
                json_data = response.json()
                posts = json_data['data']['children']
                after = json_data['data']['after']
                
                for post in posts:
                    post_data = post['data']
                    title = post_data['title']
                    
                    # Case insensitive check
                    if any(k.lower() in title.lower() for k in keywords):
                        # Convert timestamp to YYYY-MM-DD
                        date = datetime.datetime.fromtimestamp(post_data['created_utc']).strftime('%Y-%m-%d')
                        
                        data.append({
                            'Source': f'Reddit ({sub})', # Tag specific sub
                            'Title': title,
                            'Date': date,
                            'Score': post_data['score'] + post_data['num_comments'], # Simple hype metric
                            'Raw_Score': post_data['score'],
                            'Comments': post_data['num_comments']
                        })
                
                time.sleep(1) # Be polite
                
                if not after:
                    break
                    
            except Exception as e:
                print(f"Error scraping {sub}: {e}")
                break
            
    return data

def scrape_nitter(queries=['Physics', 'Chemistry']):
    """
    Scrapes Nitter (public Twitter frontend) for real-time discourse.
    """
    data = []


if __name__ == "__main__":
    # Test
    print("Scraping Reddit...")
    results = scrape_reddit(pages=1)
    print(f"Reddit: {len(results)}")
    
    print("Scraping Nitter...")
    nitter_results = scrape_nitter()
    print(f"Nitter: {len(nitter_results)}")
    for res in nitter_results[:3]:
        print(res)
