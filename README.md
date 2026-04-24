# GitHub Weekly Trending Analyzer

自动追踪 GitHub 每周热门项目，使用 AI 分析项目用途、优缺点，生成结构化周报。

## 功能

- 每周自动抓取 GitHub Trending 前10个项目
- 使用 Claude API 分析每个项目的用途、优点和局限性
- 按日期归档 Markdown 报告
- 自动标注重复出现的项目
- 通过 GitHub Actions 全自动运行，零维护

## 快速开始

### 本地运行

```bash
pip install -r requirements.txt
cp .env.example .env
# 编辑 .env，填入你的 ANTHROPIC_API_KEY
cd src
python main.py
```

### GitHub Actions 自动运行

1. Fork 本仓库
2. 在 Settings → Secrets and variables → Actions 中添加 `ANTHROPIC_API_KEY`
3. 每周日会自动运行，也可以在 Actions 页面手动触发

## 报告示例

报告保存在 `reports/YYYY-MM-DD/weekly-report.md`，包含：

- 项目基本信息（star、fork、语言）
- AI 生成的用途分析
- 优点和局限性评估
- 技术栈标签
- 重复项目标注
