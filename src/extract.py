import os
import json
import time
import datetime
import requests
from dotenv import load_dotenv

load_dotenv()
github_token = os.getenv("GITHUB_TOKEN")

if github_token is None:
    print("GITHUB_TOKEN not found in .env file")
    exit()

search_url = "https://api.github.com/search/issues"
headers = {
    "Authorization": "Bearer " + github_token,
    "Accept": "application/vnd.github+json"
}

languages = ["python", "java", "c++", "javascript"]
all_issues = []

for language in languages:
    print("Fetching issues for", language)

    for page_number in range(1, 11):
        search_query = 'label:"good first issue" state:open no:assignee is:issue language:' + language
        params = {
            "q": search_query,
            "per_page": 100,
            "page": page_number
        }

        response = requests.get(search_url, headers=headers, params=params)

        if response.status_code != 200:
            print("Error", response.status_code, response.text)
            break

        issues_on_page = response.json().get("items", [])

        if len(issues_on_page) == 0:
            break

        for issue in issues_on_page:
            issue["search_language"] = language
            all_issues.append(issue)

        print("  page", page_number, "done, total so far:", len(all_issues))
        time.sleep(2)

os.makedirs("data/raw", exist_ok=True)
today_date = datetime.date.today().strftime("%Y-%m-%d")
file_path = "data/raw/issues_" + today_date + ".json"

with open(file_path, "w", encoding="utf-8") as output_file:
    json.dump(all_issues, output_file, indent=2)

print("Saved", len(all_issues), "issues to", file_path)