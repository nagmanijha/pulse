import os
import sys
from dotenv import load_dotenv
from datetime import datetime, timedelta

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.scraper import PlayStoreScraper
from src.taxonomy import TaxonomyManager
from src.agent import ReviewAgent
from src.reporting import Reporter

def main():
    load_dotenv()
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("Error: OPENAI_API_KEY not found in .env")
        return

    # Configuration
    app_id = 'in.swiggy.android' # Example
    days_back = 3 # For demo, fetch last 3 days
    
    # Initialize components
    scraper = PlayStoreScraper(app_id)
    tm = TaxonomyManager(
        seed_file="data/taxonomy_seed.json", 
        state_file="data/taxonomy_state.json",
        api_key=api_key
    )
    agent = ReviewAgent(tm)
    reporter = Reporter()

    # Fetch Data
    start_date = datetime.now() - timedelta(days=days_back)
    reviews = scraper.fetch_reviews(start_date=start_date)
    
    # Group by date to simulate daily batches
    reviews_by_date = {}
    for r in reviews:
        date_str = r['at'].strftime("%Y-%m-%d")
        if date_str not in reviews_by_date:
            reviews_by_date[date_str] = []
        reviews_by_date[date_str].append(r)
        
    # Process Batches Sorted by Date
    for date_str in sorted(reviews_by_date.keys()):
        daily_reviews = reviews_by_date[date_str]
        agent.process_batch(date_str, daily_reviews)
        
    # Generate Report
    reporter.generate_report()

if __name__ == "__main__":
    main()
