import sys
import os
import shutil
from unittest.mock import MagicMock
from datetime import datetime, timedelta
import random

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.taxonomy import TaxonomyManager
from src.agent import ReviewAgent
from src.reporting import Reporter
from src.utils import save_json

def generate_sample_report():
    print("Generating sample report...")
    
    # ensure output dir exists
    if not os.path.exists("output"):
        os.makedirs("output")
        
    # Mock Taxonomy Manager to avoid API calls
    tm = TaxonomyManager("data/taxonomy_seed.json", "output/temp_state.json", "fake-key")
    
    # Mock classify_and_fold logic
    def mock_classify(text):
        text = text.lower()
        if "crash" in text: return "App Crash/Force Close", False
        if "login" in text: return "Login/OTP Issues", False
        if "late" in text: return "Delivery Late/Delayed", False
        if "rude" in text: return "Delivery Partner Rude/Behavior", False
        if "cold" in text: return "Food Quality - Stale/Cold", False
        if "coupon" in text: return "Coupon/Discount Not Applied", False
        if "map" in text: return "Map/Location Issue", False
        if "dark mode" in text: return "Dark Mode", True # New topic
        if "good" in text: return "Noise", False
        return "Noise", False
            
    tm.classify_and_fold = MagicMock(side_effect=mock_classify)
    tm.add_category = MagicMock() # Don't actually add to file
    
    agent = ReviewAgent(tm)
    agent.stats_file = "output/sample_stats.json"
    
    # Generate Mock Data for last 30 days
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)
    
    topics = [
        "App Crash/Force Close", "Login/OTP Issues", "Delivery Late/Delayed", 
        "Delivery Partner Rude/Behavior", "Food Quality - Stale/Cold", 
        "Coupon/Discount Not Applied", "Map/Location Issue"
    ]
    
    current_date = start_date
    while current_date <= end_date:
        date_str = current_date.strftime("%Y-%m-%d")
        
        # Random number of reviews per day (50-200)
        num_reviews = random.randint(50, 200)
        reviews = []
        
        for _ in range(num_reviews):
            # Pick a topic with some distribution
            if random.random() < 0.2:
                content = "Good app"
            else:
                topic = random.choice(topics)
                # Create semi-realistic text
                if "Crash" in topic: content = "App keeps crashing"
                elif "Login" in topic: content = "Cannot login with OTP"
                elif "Late" in topic: content = "Delivery was very late"
                elif "Rude" in topic: content = "Rude delivery guy"
                elif "Cold" in topic: content = "Food was cold"
                elif "Coupon" in topic: content = "Coupon code not working"
                elif "Map" in topic: content = "Map location wrong"
                else: content = "Issue"
            
            reviews.append({'content': content, 'at': date_str})
            
        # occasional new topic burst
        if random.random() < 0.1:
            for _ in range(5):
                reviews.append({'content': "We want dark mode", 'at': date_str})

        agent.process_batch(date_str, reviews)
        current_date += timedelta(days=1)
        
    # Generate Report
    reporter = Reporter(agent.stats_file)
    reporter.generate_report("output/sample_trend_report.csv")
    print("Sample report generated at output/sample_trend_report.csv")
    
    # Cleanup temp files
    if os.path.exists("output/temp_state.json"):
        os.remove("output/temp_state.json")
    if os.path.exists("output/sample_stats.json"):
        os.remove("output/sample_stats.json")

if __name__ == "__main__":
    generate_sample_report()
