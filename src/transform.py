import glob
import json
import os
import sys
import logging
import pandas as pd
from log_setup import setup_logging

setup_logging()


def get_repo_name(repository_url):
    # https://api.github.com/repos/owner/repo -> owner/repo
    url_parts = repository_url.split("/")
    return url_parts[-2] + "/" + url_parts[-1]


def get_label_names(labels):
    label_names = []
    for label in labels:
        label_names.append(label["name"].lower())
    return label_names


def get_difficulty(label_names):
    if "good first issue" in label_names:
        return "easy"
    return "medium"


raw_files = glob.glob("data/raw/issues_*.json")
if len(raw_files) == 0:
    logging.error("No raw file found. Run extract.py first")
    sys.exit(1)

latest_file = max(raw_files)
logging.info(f"Reading {latest_file}")

with open(latest_file, "r", encoding="utf-8") as input_file:
    raw_issues = json.load(input_file)

issues_table = pd.DataFrame(raw_issues)
logging.info(f"Issues before cleaning: {len(issues_table)}")

# keep only the columns we need
issues_table = issues_table[["id", "title", "html_url", "repository_url",
                             "labels", "created_at", "updated_at",
                             "comments", "search_language"]]

# remove duplicate issues
issues_table = issues_table.drop_duplicates(subset="id")

# remove issues not updated in the last 180 days
issues_table["updated_at"] = pd.to_datetime(issues_table["updated_at"])
cutoff_date = pd.Timestamp.now(tz="UTC") - pd.Timedelta(days=180)
issues_table = issues_table[issues_table["updated_at"] >= cutoff_date]

# new columns
issues_table["repo_name"] = issues_table["repository_url"].apply(get_repo_name)
issues_table["label_names"] = issues_table["labels"].apply(get_label_names)
issues_table["difficulty"] = issues_table["label_names"].apply(get_difficulty)
issues_table["label_names"] = issues_table["label_names"].apply(lambda names: ",".join(names))
issues_table = issues_table.rename(columns={"search_language": "language"})

# drop columns we no longer need
issues_table = issues_table.drop(columns=["repository_url", "labels"])

os.makedirs("data/clean", exist_ok=True)
issues_table.to_csv("data/clean/issues_clean.csv", index=False)
logging.info(f"Issues after cleaning: {len(issues_table)}")
logging.info("Saved to data/clean/issues_clean.csv")