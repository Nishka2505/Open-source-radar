import sys
import logging
import pandas as pd
from log_setup import setup_logging
from db_connection import get_connection

setup_logging()


def find_problems(issues_table, last_row_count):
    problems = []
    current_rows = len(issues_table)

    # check 1: file must not be empty
    if current_rows == 0:
        problems.append("Clean file has no rows")

    # check 2: row count must not drop below half of the last good run
    if last_row_count is not None and current_rows < last_row_count / 2:
        problems.append(f"Row count dropped: {current_rows} now, {last_row_count} last run")

    # check 3: important columns must exist and have no empty values
    for column_name in ["id", "repo_name", "title", "html_url", "language"]:
        if column_name not in issues_table.columns:
            problems.append(f"Missing column: {column_name}")
        else:
            empty_count = int(issues_table[column_name].isnull().sum())
            if empty_count > 0:
                problems.append(f"{empty_count} empty values in {column_name}")

    # check 4: no duplicate issue ids
    if "id" in issues_table.columns:
        duplicate_count = int(issues_table["id"].duplicated().sum())
        if duplicate_count > 0:
            problems.append(f"{duplicate_count} duplicate issue ids")

    return problems


def check_clean_file():
    issues_table = pd.read_csv("data/clean/issues_clean.csv")
    logging.info(f"Rows in clean file: {len(issues_table)}")

    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        "SELECT rows_extracted FROM run_log WHERE status = 'success' ORDER BY run_id DESC LIMIT 1"
    )
    last_run = cursor.fetchone()
    last_row_count = None
    if last_run is not None:
        last_row_count = last_run[0]

    problems = find_problems(issues_table, last_row_count)

    if len(problems) > 0:
        for problem in problems:
            logging.error(problem)
        cursor.execute(
            "INSERT INTO run_log (rows_extracted, rows_loaded, status) VALUES (%s, 0, 'failed_quality')",
            (len(issues_table),)
        )
        connection.commit()
        cursor.close()
        connection.close()
        sys.exit(1)

    cursor.close()
    connection.close()
    logging.info("All data quality checks passed")


def check_health_scores():
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT COUNT(*) FROM dim_repo WHERE health_score < 0 OR health_score > 100")
    bad_score_count = cursor.fetchone()[0]
    cursor.close()
    connection.close()

    if bad_score_count > 0:
        logging.error(f"{bad_score_count} repos have a health score outside 0-100")
        sys.exit(1)
    logging.info("Health score check passed")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        logging.error("Usage: python src/quality.py clean_file OR health_scores")
        sys.exit(1)

    if sys.argv[1] == "clean_file":
        check_clean_file()
    elif sys.argv[1] == "health_scores":
        check_health_scores()
    else:
        logging.error("Unknown check: " + sys.argv[1])
        sys.exit(1)