import os
from datetime import datetime
from utils import check_duplicate, load_history, save_history, update_history


def generate_report(projects_with_analysis, date_str=None):
    if date_str is None:
        date_str = datetime.now().strftime("%Y-%m-%d")

    report_dir = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "reports", date_str))
    os.makedirs(report_dir, exist_ok=True)

    history = load_history()

    # 生成最多收藏榜
    most_starred_path = _generate_single_report(
        projects_with_analysis,
        history,
        date_str,
        report_dir,
        sort_by="stars",
        filename="most-starred.md",
        title="GitHub 最多收藏项目榜（本周）"
    )

    # 生成飙升榜
    trending_path = _generate_single_report(
        projects_with_analysis,
        history,
        date_str,
        report_dir,
        sort_by="weekly_stars",
        filename="weekly-trending.md",
        title="GitHub 本周飙升榜"
    )

    # 更新历史记录
    for item in projects_with_analysis:
        project = item["project"]
        history = update_history(history, project["full_name"], date_str)

    save_history(history)

    return most_starred_path, trending_path


def _generate_single_report(projects_with_analysis, history, date_str, report_dir, sort_by, filename, title):
    sorted_projects = sorted(
        projects_with_analysis,
        key=lambda x: x["project"][sort_by],
        reverse=True
    )[:5]  # 只取前5个项目

    report_lines = [
        f"# {title}",
        f"**生成时间**：{date_str}",
        "**数据来源**：GitHub Trending (Weekly)",
        "",
        "---",
        "",
    ]

    for i, item in enumerate(sorted_projects, 1):
        project = item["project"]
        analysis = item["analysis"]

        is_dup, last_seen = check_duplicate(project["full_name"], history)

        report_lines.extend(_format_project_section(i, project, analysis, is_dup, last_seen))

    report_path = os.path.join(report_dir, filename)
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(report_lines))

    return report_path


def _format_project_section(index, project, analysis, is_duplicate, last_seen_date):
    lines = [
        f"## {index}. [{project['full_name']}]({project['url']})",
        f"⭐ **{project['stars']:,}** stars (+{project['weekly_stars']:,} 本周) | "
        f"🍴 **{project['forks']:,}** forks | 📝 **{project['language']}**",
        "",
        f"📅 创建于：{project.get('created_at', '未知')} | 最近更新：{project.get('updated_at', '未知')}",
        "",
        f"> {analysis.get('summary', project['description'])}",
        "",
    ]

    if is_duplicate and last_seen_date:
        lines.extend([
            f"**🔁 重复项目提示**：该项目曾在 {last_seen_date} 的报告中出现",
            "",
        ])

    lines.extend([
        "### 📌 用途",
        analysis.get("purpose", "暂无分析"),
        "",
        "### 👥 适用场景",
        analysis.get("suitable_for", "暂无分析"),
        "",
        "### ✅ 优点",
    ])

    for strength in analysis.get("strengths", []):
        lines.append(f"- {strength}")

    lines.extend([
        "",
        "### ⚠️ 局限性",
    ])

    for limitation in analysis.get("limitations", []):
        lines.append(f"- {limitation}")

    lines.extend([
        "",
        "### 🔧 技术栈",
    ])

    tech_stack = analysis.get("tech_stack", [project["language"]])
    tech_tags = " ".join([f"`{tech}`" for tech in tech_stack])
    lines.append(tech_tags)

    lines.extend([
        "",
        "---",
        "",
    ])

    return lines


if __name__ == "__main__":
    test_data = [
        {
            "project": {
                "full_name": "test/repo",
                "url": "https://github.com/test/repo",
                "description": "Test repository",
                "stars": 1000,
                "weekly_stars": 200,
                "forks": 50,
                "language": "Python",
            },
            "analysis": {
                "summary": "测试项目",
                "purpose": "这是一个测试项目，用于演示报告生成功能。",
                "strengths": ["优点1", "优点2"],
                "limitations": ["局限1"],
                "tech_stack": ["Python", "FastAPI"],
            },
        }
    ]

    report_path = generate_report(test_data, "2026-04-23")
    print(f"报告已生成：{report_path}")
