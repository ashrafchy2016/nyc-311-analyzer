import sqlite3
import matplotlib.pyplot as plt
import pandas as pd

DB_PATH = "nyc311.db"
CHARTS = "charts"


def _bar_chart(df, x, y, title, xlabel, ylabel, path, rotate=45):
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.bar(df[x].astype(str), df[y])
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    plt.xticks(rotation=rotate, ha="right" if rotate else "center")
    plt.tight_layout()
    plt.savefig(path)
    plt.close()


def q1_top_complaints(conn):
    print("\n=== Question 1: Top complaint types ===")
    sql = """
        SELECT complaint_type, COUNT(*) AS count
        FROM complaints
        GROUP BY complaint_type
        ORDER BY count DESC
        LIMIT 10
    """
    df = pd.read_sql_query(sql, conn)
    print(df.to_string(index=False))
    _bar_chart(
        df, "complaint_type", "count",
        title="Top 10 Complaint Types (NYC 311, Jan 2024)",
        xlabel="Complaint Type", ylabel="Number of Complaints",
        path=f"{CHARTS}/top_complaints.png",
    )


def q2_by_borough(conn):
    print("\n=== Question 2: Complaints by borough ===")
    sql = """
        SELECT borough, COUNT(*) AS count
        FROM complaints
        WHERE borough IS NOT NULL AND borough <> 'Unspecified'
        GROUP BY borough
        ORDER BY count DESC
    """
    df = pd.read_sql_query(sql, conn)
    print(df.to_string(index=False))
    _bar_chart(
        df, "borough", "count",
        title="Complaints by Borough (NYC 311, Jan 2024)",
        xlabel="Borough", ylabel="Number of Complaints",
        path=f"{CHARTS}/by_borough.png",
    )


def q3_by_hour(conn):
    print("\n=== Question 3: Complaints by hour of day ===")
    sql = """
        SELECT strftime('%H', created_date) AS hour, COUNT(*) AS count
        FROM complaints
        WHERE created_date IS NOT NULL
        GROUP BY hour
        ORDER BY hour
    """
    df = pd.read_sql_query(sql, conn)
    print(df.to_string(index=False))
    _bar_chart(
        df, "hour", "count",
        title="Complaints by Hour of Day (NYC 311, Jan 2024)",
        xlabel="Hour (00-23)", ylabel="Number of Complaints",
        path=f"{CHARTS}/by_hour.png",
        rotate=0,
    )


def q4_by_agency(conn):
    print("\n=== Question 4: Top agencies by volume ===")
    sql = """
        SELECT agency, COUNT(*) AS count
        FROM complaints
        GROUP BY agency
        ORDER BY count DESC
        LIMIT 10
    """
    df = pd.read_sql_query(sql, conn)
    print(df.to_string(index=False))
    _bar_chart(
        df, "agency", "count",
        title="Top 10 Agencies by Complaint Volume (NYC 311, Jan 2024)",
        xlabel="Agency", ylabel="Number of Complaints",
        path=f"{CHARTS}/by_agency.png",
    )


def q5_avg_resolution(conn):
    print("\n=== Question 5: Average resolution time for top complaint types ===")
    # Step 1: pull just the top-10 complaint type names (cheap aggregate).
    top10 = pd.read_sql_query(
        """
        SELECT complaint_type
        FROM complaints
        GROUP BY complaint_type
        ORDER BY COUNT(*) DESC
        LIMIT 10
        """,
        conn,
    )["complaint_type"].tolist()

    # Step 2: load only closed rows for those 10 types, only the 3 columns we need.
    placeholders = ",".join("?" * len(top10))
    rows = pd.read_sql_query(
        f"""
        SELECT complaint_type, created_date, closed_date
        FROM complaints
        WHERE closed_date IS NOT NULL
          AND complaint_type IN ({placeholders})
        """,
        conn,
        params=top10,
    )

    # Step 3-5: parse dates and compute hours in vectorized pandas (fast).
    rows["created_date"] = pd.to_datetime(rows["created_date"], errors="coerce")
    rows["closed_date"] = pd.to_datetime(rows["closed_date"], errors="coerce")
    rows["resolution_hours"] = (
        rows["closed_date"] - rows["created_date"]
    ).dt.total_seconds() / 3600
    rows = rows[rows["resolution_hours"] >= 0]

    # Step 6: average per complaint type, sorted longest-to-shortest.
    df = (
        rows.groupby("complaint_type")["resolution_hours"]
        .mean()
        .sort_values(ascending=False)
        .reset_index()
        .rename(columns={"resolution_hours": "avg_hours"})
    )
    print(df.to_string(index=False))

    _bar_chart(
        df, "complaint_type", "avg_hours",
        title="Avg Resolution Time, Top 10 Complaint Types (NYC 311, Jan 2024)",
        xlabel="Complaint Type", ylabel="Average Hours to Close",
        path=f"{CHARTS}/avg_resolution.png",
    )


def main():
    conn = sqlite3.connect(DB_PATH)
    try:
        q1_top_complaints(conn)
        q2_by_borough(conn)
        q3_by_hour(conn)
        q4_by_agency(conn)
        q5_avg_resolution(conn)
    finally:
        conn.close()
    print(f"\nCharts written to ./{CHARTS}/")


if __name__ == "__main__":
    main()
