from google_play_scraper import Sort, reviews_all, reviews
from datetime import datetime, timedelta
import pandas as pd
import time

class PlayStoreScraper:
    def __init__(self, app_id, country='in', lang='en'):
        self.app_id = app_id
        self.country = country
        self.lang = lang

    def fetch_reviews(self, start_date=None, count=1000):
        """
        Fetch reviews from the Play Store.
        
        Args:
            start_date (datetime, optional): Only fetch reviews after this date.
            count (int): Number of reviews to fetch (if start_date is None).
            
        Returns:
            list: List of dictionaries containing review data.
        """
        print(f"Fetching reviews for {self.app_id}...")
        
        # If we have a start date, we need to fetch enough to ensure we cover the range
        # There's no direct date filter in the API, so we fetch latest and filter
        
        result, continuation_token = reviews(
            self.app_id,
            lang=self.lang,
            country=self.country,
            sort=Sort.NEWEST,
            count=count if not start_date else 2000 # Fetch more if filtering by date to be safe
        )
        
        fetched_reviews = result
        
        # If start_date is provided, keep fetching until we pass it
        if start_date:
            while continuation_token:
                last_review_date = fetched_reviews[-1]['at']
                if last_review_date < start_date:
                    break
                
                print(f"Fetched {len(fetched_reviews)} reviews so far. Last date: {last_review_date}")
                
                new_result, continuation_token = reviews(
                    self.app_id,
                    lang=self.lang,
                    country=self.country,
                    sort=Sort.NEWEST,
                    count=2000,
                    continuation_token=continuation_token
                )
                fetched_reviews.extend(new_result)
                time.sleep(1) # Be nice to the API
        
        # Filter by date
        cleaned_reviews = []
        for r in fetched_reviews:
            if start_date and r['at'] < start_date:
                continue
                
            cleaned_reviews.append({
                'reviewId': r['reviewId'],
                'content': r['content'],
                'score': r['score'],
                'at': r['at'],
                'userName': r['userName']
            })
            
        print(f"Total relevant reviews fetched: {len(cleaned_reviews)}")
        return cleaned_reviews

if __name__ == "__main__":
    # Test
    scraper = PlayStoreScraper('in.swiggy.android')
    # Fetch last 2 days
    start_date = datetime.now() - timedelta(days=2)
    reviews_data = scraper.fetch_reviews(start_date=start_date)
    print(f"Fetched {len(reviews_data)} reviews.")
