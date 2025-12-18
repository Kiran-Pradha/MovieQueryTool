import pandas as pd
import oracledb

CLEANED_FILE = "../data/movies_cleaned.csv"

# DSN for your XE database
dsn="localhost:1521/XE"
username = "MOVIES_USER"
password = "movies_pass"

# Initialize Thick mode
oracledb.init_oracle_client(lib_dir=r"C:\\instantclient-basic-windows\\instantclient_23_8")


def safe_number(val):
    try:
        if pd.isna(val):
            return None
        return float(val)
    except Exception:
        return None


def main():
    # Read CSV
    df = pd.read_csv(CLEANED_FILE)

    df = df.where(pd.notnull(df), None)

    # Connect using Thick mode
    connection = oracledb.connect(user=username, password=password, dsn=dsn)
    cursor = connection.cursor()

    sql = """
    INSERT INTO movies (
        title, released_year, certificates, runtime_minutes, genre, imdb_rating,
        meta_score, director, star1, star2, star3, star4, no_of_votes, gross, overview
    ) VALUES (
        :1, :2, :3, :4, :5, :6,
        :7, :8, :9, :10, :11, :12, :13, :14, :15
    )
    """

    # Prepare data
    data = [
        (
            row["Series_Title"],
            safe_number(row["Released_Year"]),
            row["Certificates"],
            safe_number(row["Runtime_Minutes"]),
            row["Genre"],
            safe_number(row["IMDB_Rating"]),
            safe_number(row["Meta_score"]),
            row["Director"],
            row["Star1"],
            row["Star2"],
            row["Star3"],
            row["Star4"],
            safe_number(row["No_of_Votes"]),
            safe_number(row["Gross"]),
            row["Overview"]
        )
        for _, row in df.iterrows()
    ]

    # Debug sample
    print("🔎 Sample rows to insert:")
    for r in data[:5]:
        print(r)

    # Insert data
    cursor.executemany(sql, data, batcherrors=True)
    connection.commit()

    print(f"✅ Inserted {len(data)} rows into movies table")

    cursor.close()
    connection.close()


if __name__ == "__main__":
    main()
