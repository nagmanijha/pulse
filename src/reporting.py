import pandas as pd
from .utils import load_json

class Reporter:
    def __init__(self, stats_file="data/daily_stats.json"):
        self.stats_file = stats_file

    def generate_report(self, output_file="output/trend_report.csv"):
        stats = load_json(self.stats_file)
        if not stats:
            print("No stats to report.")
            return

        # Convert to DataFrame
        # Data structure: { "date": { "topic": count } }
        # Rows: Topics, Cols: Dates
        
        df = pd.DataFrame(stats).fillna(0).astype(int)
        
        # The DataFrame from dict is likely Dates as Columns, Topics as Index
        # structure: pd.DataFrame({'2023-01-01': {'Topic A': 10}})
        # Index will be Topics.
        
        # Sort columns by date
        df = df.reindex(sorted(df.columns), axis=1)
        
        # Save
        df.to_csv(output_file)
        print(f"Report saved to {output_file}")
        return df

    def print_report(self):
        stats = load_json(self.stats_file)
        if not stats:
            return
        df = pd.DataFrame(stats).fillna(0).astype(int)
        print(df)
