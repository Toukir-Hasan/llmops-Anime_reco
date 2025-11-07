import pandas as pd


class AnimeDataLoader:
    """Simple loader for anime CSV data.

    This class reads an input CSV, checks that the minimal expected columns
    exist, combines title, synopsis and genres into a single text column
    called `combined_info`, writes that column to `processed_csv` and
    returns the path to the written file.
    """

    def __init__(self, original_csv: str, processed_csv: str):
        # paths for input and output CSV files
        self.original_csv = original_csv
        self.processed_csv = processed_csv

    def load_and_process(self):
        # Read the original CSV; skip malformed lines and drop rows with any NaNs
        df = pd.read_csv(self.original_csv, encoding='utf-8', on_bad_lines='skip').dropna()

        # Required columns that must be present in the input CSV
        required_cols = {'Name', 'Genres', 'sypnopsis'}

        # If any required columns are missing, raise a clear error
        missing = required_cols - set(df.columns)
        if missing:
            raise ValueError("Missing column in CSV file: %s" % missing)

        # Create a single text field useful for downstream text processing
        df['combined_info'] = (
            "Title: " + df["Name"] + " Overview: " + df["sypnopsis"] + " Genres: " + df["Genres"]
        )

        # Write only the combined column to the processed CSV and return the path
        df[['combined_info']].to_csv(self.processed_csv, index=False, encoding='utf-8')

        return self.processed_csv