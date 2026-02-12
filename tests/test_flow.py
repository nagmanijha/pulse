import unittest
from unittest.mock import MagicMock, patch
import sys
import os
import shutil

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.taxonomy import TaxonomyManager
from src.agent import ReviewAgent
from src.reporting import Reporter

class TestEndToEnd(unittest.TestCase):
    def setUp(self):
        # Setup test data directory
        self.test_data_dir = "tests/data"
        if not os.path.exists(self.test_data_dir):
            os.makedirs(self.test_data_dir)
            
        self.seed_file = os.path.join(self.test_data_dir, "seed.json")
        with open(self.seed_file, 'w') as f:
            f.write('{"issues": ["App Crash"], "requests": [], "noise": ["Good"]}')
            
        self.state_file = os.path.join(self.test_data_dir, "state.json")
        self.stats_file = os.path.join(self.test_data_dir, "stats.json")
        
    def tearDown(self):
        # Cleanup
        if os.path.exists(self.test_data_dir):
            shutil.rmtree(self.test_data_dir)

    @patch('src.taxonomy.OpenAI')
    def test_flow(self, mock_openai):
        # Mock OpenAI response
        mock_completion = MagicMock()
        mock_completion.choices[0].message.content = "App Crash"
        
        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = mock_completion
        mock_openai.return_value = mock_client
        
        # Initialize
        tm = TaxonomyManager(self.seed_file, self.state_file, "fake-key")
        
        # Override is_noise for deterministic test
        tm.is_noise = MagicMock(return_value=False)
        
        agent = ReviewAgent(tm)
        agent.stats_file = self.stats_file
        
        # Test Data
        reviews = [
            {'content': 'The app crashed again', 'at': '2023-01-01'},
            {'content': 'It crashes accurately', 'at': '2023-01-01'}
        ]
        
        # Process
        agent.process_batch("2023-01-01", reviews)
        
        # Verification
        stats = agent.get_stats()
        self.assertIn("2023-01-01", stats)
        self.assertEqual(stats["2023-01-01"]["App Crash"], 2)
        
        # Reporting
        reporter = Reporter(self.stats_file)
        df = reporter.generate_report(os.path.join(self.test_data_dir, "report.csv"))
        
        self.assertTrue(os.path.exists(os.path.join(self.test_data_dir, "report.csv")))
        print("\nTest passed: Flow executed successfully.")

if __name__ == '__main__':
    unittest.main()
