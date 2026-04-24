import os
import re
import requests
from bs4 import BeautifulSoup
from datetime import datetime

TRENDING_URL = "https://github.com/trending?since=weekly"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
}


def fetch_trending(top_n=10):
    resp = requests.get(TRENDING_URL, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    articles = soup.select("article.Box-row")

    projects = []
    for article in articles[:top_n]:
        project = _parse_article(article)
        if project:
            projects.append(project)
    return projects


def _parse_article(article):
    title_tag = article.select_one("h2 a")
    if not title_tag:
        return None

    repo_path = title_tag["href"].strip("/")
    owner, repo = repo_path.split("/", 1)

    desc_tag = article.select_one("p")
    description = desc_tag.get_text(strip=True) if desc_tag else ""

    lang_tag = article.select_one("[itemprop='programmingLanguage']")
    language = lang_tag.get_text(strip=True) if lang_tag else "Unknown"

    stars_text = ""
    forks_text = ""
    links = article.select("a.Link--muted")
    for link in links:
        href = link.get("href", "")
        if "/stargazers" in href:
            stars_text = link.get_text(strip=True)
        elif "/forks" in href or "/network/members" in href:
            forks_text = link.get_text(strip=True)

    weekly_stars_tag = article.select_one("span.d-inline-block.float-sm-right")
    weekly_stars_text = weekly_stars_tag.get_text(strip=True) if weekly_stars_tag else "0"

    return {
        "owner": owner,
        "repo": repo,
        "full_name": repo_path,
        "url": f"https://github.com/{repo_path}",
        "description": description,
        "language": language,
        "stars": _parse_number(stars_text),
        "forks": _parse_number(forks_text),
        "weekly_stars": _parse_number(weekly_stars_text),
        "created_at": "未知",
        "updated_at": "未知",
    }


def _parse_number(text):
    text = text.replace(",", "").strip()
    match = re.search(r"[\d,.]+", text)
    if not match:
        return 0
    num_str = match.group().replace(",", "")
    return int(float(num_str))


def fetch_readme(owner, repo):
    api_url = f"https://api.github.com/repos/{owner}/{repo}/readme"
    headers = {
        **HEADERS,
        "Accept": "application/vnd.github.v3.raw",
    }

    github_token = os.getenv("GITHUB_TOKEN")
    if github_token:
        headers["Authorization"] = f"token {github_token}"

    try:
        resp = requests.get(api_url, headers=headers, timeout=30)
        if resp.status_code == 200:
            return resp.text
    except requests.RequestException:
        pass
    return ""


def fetch_repo_dates(owner, repo):
    api_url = f"https://api.github.com/repos/{owner}/{repo}"
    headers = {**HEADERS}

    github_token = os.getenv("GITHUB_TOKEN")
    if github_token:
        headers["Authorization"] = f"token {github_token}"

    try:
        resp = requests.get(api_url, headers=headers, timeout=30)
        if resp.status_code == 200:
            data = resp.json()
            created_at = data.get("created_at", "")
            updated_at = data.get("updated_at", "")

            created_formatted = _format_date(created_at) if created_at else "未知"
            updated_formatted = _format_date(updated_at) if updated_at else "未知"

            return {
                "created_at": created_formatted,
                "updated_at": updated_formatted
            }
        else:
            print(f"   ⚠️ API 返回状态码 {resp.status_code}，无法获取日期信息")
    except requests.RequestException as e:
        print(f"   ⚠️ 获取日期信息失败: {str(e)}")

    return {"created_at": "未知", "updated_at": "未知"}


def _format_date(iso_date_str):
    try:
        # 尝试解析带 Z 的格式
        if iso_date_str.endswith("Z"):
            dt = datetime.strptime(iso_date_str, "%Y-%m-%dT%H:%M:%SZ")
        else:
            # 尝试解析带时区的格式
            dt = datetime.fromisoformat(iso_date_str.replace("Z", "+00:00"))
        return f"{dt.year}年{dt.month}月{dt.day}日"
    except (ValueError, AttributeError):
        return "未知"


if __name__ == "__main__":
    projects = fetch_trending(10)
    for i, p in enumerate(projects, 1):
        print(f"{i}. {p['full_name']} - ⭐{p['stars']} (+{p['weekly_stars']} this week)")
        print(f"   {p['description'][:80]}")
        print()
