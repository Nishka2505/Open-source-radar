import logging
import pandas as pd
from db_connection import get_connection
from log_setup import setup_logging

setup_logging()

issues_table = pd.read_csv("data/clean/issues_clean.csv")
issues_table["created_date"] = pd.to_datetime(issues_table["created_at"]).dt.date
logging.info(f"Rows to load: {len(issues_table)}")

connection = get_connection()
cursor = connection.cursor()

# 1. fill the dimension tables first
for repo_name in issues_table["repo_name"].unique():
    cursor.execute(
        "INSERT INTO dim_repo (repo_name) VALUES (%s) ON CONFLICT (repo_name) DO NOTHING",
        (repo_name,)
    )

for language_name in issues_table["language"].unique():
    cursor.execute(
        "INSERT INTO dim_language (language_name) VALUES (%s) ON CONFLICT (language_name) DO NOTHING",
        (language_name,)
    )

for full_date in issues_table["created_date"].unique():
    cursor.execute(
        "INSERT INTO dim_date (full_date) VALUES (%s) ON CONFLICT (full_date) DO NOTHING",
        (full_date,)
    )

# 2. read back the ids so we can link them in the fact table
cursor.execute("SELECT repo_name, repo_id FROM dim_repo")
repo_ids = dict(cursor.fetchall())

cursor.execute("SELECT language_name, language_id FROM dim_language")
language_ids = dict(cursor.fetchall())

cursor.execute("SELECT full_date, date_id FROM dim_date")
date_ids = dict(cursor.fetchall())

# 3. insert issues, update them if they already exist
rows_loaded = 0

for index, row in issues_table.iterrows():
    cursor.execute(
        """
        INSERT INTO fact_issues
            (issue_id, repo_id, language_id, date_id, title, url, difficulty, comments, last_seen)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, CURRENT_DATE)
        ON CONFLICT (issue_id) DO UPDATE SET
            title = EXCLUDED.title,
            difficulty = EXCLUDED.difficulty,
            comments = EXCLUDED.comments,
            loaded_at = NOW(),
            last_seen = CURRENT_DATE
        """,
        (
            int(row["id"]),
            repo_ids[row["repo_name"]],
            language_ids[row["language"]],
            date_ids[row["created_date"]],
            row["title"],
            row["html_url"],
            row["difficulty"],
            int(row["comments"])
        )
    )
    rows_loaded = rows_loaded + 1

# 4. write one row in the run log
cursor.execute(
    "INSERT INTO run_log (rows_extracted, rows_loaded, status) VALUES (%s, %s, %s)",
    (len(issues_table), rows_loaded, "success")
)

connection.commit()

cursor.execute("SELECT COUNT(*) FROM fact_issues")
logging.info(f"Total rows in fact_issues: {cursor.fetchone()[0]}")

cursor.close()
connection.close()