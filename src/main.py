import os
import sys
import time
import io
import json
from datetime import datetime, timedelta

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
from scraper import fetch_trending, fetch_readme, fetch_repo_dates
from analyzer import analyze_project, init_client
from reporter import generate_report

HISTORY_FILE = os.path.join(os.path.dirname(__file__), "..", "reports", "history.json")


def should_run():
    """距上次报告满7天才执行，用 --force 可跳过检查"""
    if "--force" in sys.argv:
        return True

    if not os.path.exists(HISTORY_FILE):
        return True

    with open(HISTORY_FILE, "r", encoding="utf-8") as f:
        history = json.load(f)

    if not history:
        return True

    last_dates = [v["last_seen"] for v in history.values()]
    latest = max(last_dates)
    latest_date = datetime.strptime(latest, "%Y-%m-%d")
    days_since = (datetime.now() - latest_date).days

    if days_since < 7:
        print(f"⏳ 距上次报告（{latest}）仅过了 {days_since} 天，未满7天")
        print("   如需强制执行，请使用: python main.py --force")
        return False

    return True


def print_progress(current, total, project_name):
    bar_len = 30
    filled = int(bar_len * current / total)
    bar = "█" * filled + "░" * (bar_len - filled)
    percent = int(100 * current / total)
    sys.stdout.write(f"\r  [{bar}] {percent}% ({current}/{total}) {project_name[:40]:<40}")
    sys.stdout.flush()
    if current == total:
        print()


def main():
    load_dotenv()

    print("========================================")
    print("  GitHub Weekly Trending 分析工具")
    print("========================================")
    print()
    print("🚀 开始执行...")

    if not should_run():
        return

    print("📡 正在获取 GitHub Trending 数据...")
    projects = fetch_trending(10)
    if not projects:
        print("❌ 未获取到任何项目，请检查网络连接")
        sys.exit(1)
    print(f"✅ 获取到 {len(projects)} 个项目")
    print()

    print("🤖 正在初始化 AI 分析...")
    init_client()
    print()

    results = []
    total = len(projects)
    for i, project in enumerate(projects, 1):
        print(f"📖 [{i}/{total}] {project['full_name']}")

        # 获取日期信息
        dates = fetch_repo_dates(project["owner"], project["repo"])
        project["created_at"] = dates["created_at"]
        project["updated_at"] = dates["updated_at"]

        readme = fetch_readme(project["owner"], project["repo"])
        if not readme:
            print(f"   ⚠️ 未获取到 README，将基于描述进行分析")

        analysis = analyze_project(project, readme)
        results.append({"project": project, "analysis": analysis})

        print_progress(i, total, project["full_name"])
        print()

        if i < total:
            time.sleep(1)

    print("📝 正在生成报告...")
    most_starred_path, trending_path = generate_report(results)
    print()
    print("========================================")
    print(f"  ✅ 最多收藏榜已生成：{most_starred_path}")
    print(f"  ✅ 飙升榜已生成：{trending_path}")
    print("========================================")


if __name__ == "__main__":
    main()
