import os
import time
import datetime
import requests
from dotenv import load_dotenv
from db_connection import get_connection
from health_score import calculate_health_score

load_dotenv()
github_token = os.getenv("GITHUB_TOKEN")

headers = {
    "Authorization": "Bearer " + github_token,
    "Accept": "application/vnd.github+json"
}

connection = get_connection()
cursor = connection.cursor()

# only repos never scored, or scored more than 7 days ago
cursor.execute(
    """
    SELECT repo_id, repo_name FROM dim_repo
    WHERE health_updated_at IS NULL
       OR health_updated_at < NOW() - INTERVAL '7 days'
    """
)
repos_to_score = cursor.fetchall()
print("Repos to score:", len(repos_to_score))

now_time = datetime.datetime.now(datetime.timezone.utc)

for repo_id, repo_name in repos_to_score:
    # call 1: basic repo details
    repo_response = requests.get("https://api.github.com/repos/" + repo_name, headers=headers)
    if repo_response.status_code != 200:
        print("Skipping", repo_name, "status", repo_response.status_code)
        continue

    repo_data = repo_response.json()
    stars = repo_data["stargazers_count"]
    last_push = datetime.datetime.fromisoformat(repo_data["pushed_at"].replace("Z", "+00:00"))
    days_since_push = (now_time - last_push).days

    # call 2: last 30 closed pull requests
    pulls_response = requests.get(
        "https://api.github.com/repos/" + repo_name + "/pulls",
        headers=headers,
        params={"state": "closed", "per_page": 30}
    )
    merge_rate = 0
    if pulls_response.status_code == 200:
        closed_pulls = pulls_response.json()
        if len(closed_pulls) > 0:
            merged_count = 0
            for pull in closed_pulls:
                if pull["merged_at"] is not None:
                    merged_count = merged_count + 1
            merge_rate = merged_count / len(closed_pulls)

    health_score = calculate_health_score(days_since_push, merge_rate, stars)

    cursor.execute(
        "UPDATE dim_repo SET health_score = %s, health_updated_at = NOW() WHERE repo_id = %s",
        (health_score, repo_id)
    )
    connection.commit()
    print(repo_name, "->", health_score)
    time.sleep(1)

cursor.close()
connection.close()
print("Done")