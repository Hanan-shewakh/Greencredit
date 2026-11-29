"""Download the loan dataset to data/raw/loans.csv. Ready to use: no TODO here."""
import urllib.request
from pathlib import Path

URL = ("https://raw.githubusercontent.com/ShannonT20/Zim_Loan_Default_Dataset/"
       "main/Zimbabwe_Loan_Default_Dataset.csv")
TARGET = Path(__file__).resolve().parents[1] / "data" / "raw" / "loans.csv"

if __name__ == "__main__":
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    partial = TARGET.with_suffix(".part")
    urllib.request.urlretrieve(URL, partial)
    partial.replace(TARGET)
    print(f"Saved {TARGET}")
