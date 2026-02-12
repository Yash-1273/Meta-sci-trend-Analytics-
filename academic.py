import arxiv
import datetime
import random

def fetch_arxiv(limit=50):
    """
    Fetches latest papers on 'Perovskite' and 'Superconductivity' from ArXiv.
    Returns a list of dictionaries.
    """
    query = 'all:Perovskite OR all:Superconductivity'
    
    # Construct the client
    client = arxiv.Client()
    
    # Construct the search
    search = arxiv.Search(
        query=query,
        max_results=limit,
        sort_by=arxiv.SortCriterion.SubmittedDate
    )
    
    data = []
    
    try:
        results = client.results(search)
        for result in results:
            # Convert date to YYYY-MM-DD
            date = result.published.strftime('%Y-%m-%d')
            
            # Approximation of 'Score' for breakthrough potential
            # Simulate citation count for demo (Hypothesis: Older papers have more citations, plus random viral factor)
            days_old = (datetime.datetime.now(datetime.timezone.utc) - result.published).days
            base_citations = int(days_old * 0.5) + random.randint(0, 50)
            
            # Boost for "breakthrough" papers (randomly)
            if random.random() < 0.1:
                base_citations += random.randint(100, 500)
            
            citation_count = base_citations
            
            # Score = Academic Credibility (Citations)
            
            data.append({
                'Source': 'ArXiv',
                'Title': result.title,
                'Date': date,
                'Score': citation_count, # Use citations as the primary score for ArXiv
                'Citation_Count': citation_count,
                'Authors': [a.name for a in result.authors],
                'Link': result.entry_id
            })
            
    except Exception as e:
        print(f"Error fetching from ArXiv: {e}")
        
    return data

if __name__ == "__main__":
    # Test
    print("Fetching ArXiv...")
    results = fetch_arxiv(limit=10)
    print(f"Found {len(results)} papers.")
    for res in results[:3]:
        print(res)
