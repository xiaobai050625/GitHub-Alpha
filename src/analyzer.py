import json
import os
from openai import OpenAI
from utils import truncate_text

client = None


def init_client():
    global client
    api_key = os.getenv("OPENAI_API_KEY")
    base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")

    if not api_key:
        raise ValueError("OPENAI_API_KEY 环境变量未设置")

    client = OpenAI(api_key=api_key, base_url=base_url)


def analyze_project(project, readme_content):
    if client is None:
        init_client()

    readme_truncated = truncate_text(readme_content, 5000)

    prompt = f"""你是一个开源项目分析专家。请分析以下 GitHub 项目：

项目名：{project['full_name']}
描述：{project['description']}
Star 数：{project['stars']}
主要语言：{project['language']}
README：
{readme_truncated}

请用中文输出 JSON 格式的分析结果，包含：
1. summary: 一句话概括（20字内）
2. purpose: 项目用途和解决的问题（50-100字）
3. suitable_for: 用大白话描述适合什么人或什么情况使用（30-50字，要具体、接地气，让普通用户一看就懂能不能用）
4. strengths: 3-5个核心优点（每个15-30字）
5. limitations: 2-3个潜在局限或注意事项（每个15-30字）
6. tech_stack: 主要技术栈列表

要求：客观中立，既要肯定创新点，也要指出可能的局限性。suitable_for要用口语化表达，避免术语堆砌。只输出 JSON，不要其他内容。"""

    model = os.getenv("OPENAI_MODEL", "gpt-4")

    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=2000,
        temperature=0.3,
    )

    response_text = response.choices[0].message.content.strip()

    if response_text.startswith("```json"):
        response_text = response_text[7:]
    if response_text.startswith("```"):
        response_text = response_text[3:]
    if response_text.endswith("```"):
        response_text = response_text[:-3]
    response_text = response_text.strip()

    try:
        analysis = json.loads(response_text)
        return analysis
    except json.JSONDecodeError:
        return {
            "summary": "AI 分析失败",
            "purpose": response_text[:200],
            "suitable_for": "分析过程出现错误",
            "strengths": ["分析过程出现错误"],
            "limitations": ["无法生成完整分析"],
            "tech_stack": [project["language"]],
        }


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()

    test_project = {
        "full_name": "anthropics/anthropic-sdk-python",
        "description": "Python SDK for Claude API",
        "stars": 1500,
        "language": "Python",
    }

    test_readme = "# Anthropic Python SDK\n\nOfficial Python SDK for Claude API..."

    result = analyze_project(test_project, test_readme)
    print(json.dumps(result, ensure_ascii=False, indent=2))
