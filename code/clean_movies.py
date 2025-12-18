import pandas as pd
import re

RAW_FILE = "../data/raw_movies.csv"
CLEANED_CSV = "../data/movies_cleaned.csv"
CLEANED_XLSX = "../data/movies_cleaned.xlsx"


def clean_runtime(runtime_str):
    if pd.isna(runtime_str):
        return None
    match = re.search(r"(\d+)", str(runtime_str))
    return int(match.group(1)) if match else None


def clean_gross(gross_str):
    if pd.isna(gross_str):
        return None
    s = str(gross_str).replace(",", "").replace("$", "").strip()
    if s == "" or s.lower() in ["nan", "na", "none", "--"]:
        return None
    try:
        return int(float(s))
    except ValueError:
        return None


def main():
    print("Loading dataset...")
    df = pd.read_csv(RAW_FILE)

    print("Initial shape:", df.shape)

    # Cleaning numeric columns
    df["Released_Year"] = pd.to_numeric(df["Released_Year"], errors="coerce").astype("Int64")
    df["Runtime_Minutes"] = df["Runtime"].apply(clean_runtime)
    df["IMDB_Rating"] = pd.to_numeric(df["IMDB_Rating"], errors="coerce")
    df["Meta_score"] = pd.to_numeric(df["Meta_score"], errors="coerce").astype("Int64")
    df["No_of_Votes"] = pd.to_numeric(df["No_of_Votes"].astype(str).str.replace(",", ""), errors="coerce").astype("Int64")
    df["Gross"] = df["Gross"].apply(clean_gross).astype("Int64")

    # Remove duplicates
    df = df.drop_duplicates(subset=["Series_Title"])

    # Strip text fields
    text_cols = ["Series_Title", "Certificates", "Genre", "Director", "Star1", "Star2", "Star3", "Star4"]
    for col in text_cols:
        df[col] = df[col].astype(str).str.strip()

    # Final cleaned dataset
    cleaned = df[[
        "Series_Title", "Released_Year", "Certificates", "Runtime_Minutes", "Genre",
        "IMDB_Rating", "Meta_score", "Director", "Star1", "Star2", "Star3", "Star4",
        "No_of_Votes", "Gross", "Overview"
    ]]

    print("Final shape:", cleaned.shape)

    # Save cleaned dataset
    cleaned.to_csv(CLEANED_CSV, index=False)
    cleaned.to_excel(CLEANED_XLSX, index=False)

    print(f"✅ Saved cleaned data -> {CLEANED_CSV}, {CLEANED_XLSX}")


if __name__ == "__main__":
    main()
