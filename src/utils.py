import json
import os
from datetime import datetime, timedelta

HISTORY_FILE = os.path.join(os.path.dirname(__file__), "..", "reports", "history.json")


def load_history():
    if not os.path.exists(HISTORY_FILE):
        return {}
    with open(HISTORY_FILE, "r", encoding="utf-8") as f:
        content = f.read().strip()
        if not content:
            return {}
        return json.loads(content)


def save_history(history):
    os.makedirs(os.path.dirname(HISTORY_FILE), exist_ok=True)
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)


def check_duplicate(repo_name, history):
    four_weeks_ago = (datetime.now() - timedelta(weeks=4)).strftime("%Y-%m-%d")
    if repo_name in history:
        last_seen = history[repo_name]["last_seen"]
        if last_seen >= four_weeks_ago:
            return True, last_seen
    return False, None


def update_history(history, repo_name, date_str):
    if repo_name in history:
        history[repo_name]["appearances"].append(date_str)
        history[repo_name]["last_seen"] = date_str
        history[repo_name]["count"] = len(history[repo_name]["appearances"])
    else:
        history[repo_name] = {
            "first_seen": date_str,
            "last_seen": date_str,
            "appearances": [date_str],
            "count": 1,
        }
    return history


def truncate_text(text, max_length=5000):
    if len(text) <= max_length:
        return text
    return text[:max_length] + "\n\n... (内容已截断)"
