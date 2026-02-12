from datetime import datetime
from collections import defaultdict
from .taxonomy import TaxonomyManager
from .utils import load_json, save_json
import os

class ReviewAgent:
    def __init__(self, taxonomy_manager: TaxonomyManager):
        self.tm = taxonomy_manager
        # Stats file: { "date": { "topic": count } }
        self.stats_file = "data/daily_stats.json"
        if os.path.exists(self.stats_file):
            self.stats = load_json(self.stats_file)
        else:
            self.stats = {}
            
        # Pending topics: { "topic": count }
        self.pending_topics = defaultdict(int)

    def process_batch(self, date_str, reviews):
        """
        Process a batch of reviews for a given date.
        """
        print(f"Processing batch for {date_str} with {len(reviews)} reviews...")
        
        if date_str not in self.stats:
            self.stats[date_str] = defaultdict(int)
            
        for review in reviews:
            text = review['content']
            
            # Classification / Folding
            topic, is_new = self.tm.classify_and_fold(text)
            
            if topic == "Noise":
                continue
                
            if is_new:
                # Check threshold
                self.pending_topics[topic] += 1
                if self.pending_topics[topic] >= 3:
                    print(f"New Topic Created: {topic}")
                    self.tm.add_category(topic)
                    # Move pending counts to stats? 
                    # For simplicity, we just start counting it officially now, 
                    # or backward update. Let's just start counting.
                    self.stats[date_str][topic] += 1
                    del self.pending_topics[topic]
                else:
                    # Keep it pending, don't add to daily stats yet?
                    # Or add to a "Others/Pending" bucket.
                    pass
            else:
                self.stats[date_str][topic] += 1
                
        # Save stats
        save_json(self.stats, self.stats_file)
        print(f"Batch processing complete for {date_str}.")

    def get_stats(self):
        return self.stats
