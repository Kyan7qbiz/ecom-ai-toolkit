# ecom-ai-toolkit — 跨境电商 AI Skills、浏览器扩展与工具合集

[English](./README.md) | 简体中文

个人开发的 **AI Agent Skills**、**浏览器扩展程序**、**独立软件应用** 与 **自动化工具脚本** 统一归档仓库，聚焦跨境电商数据分析、选品调研与日常提效工作流。

---

## 仓库目录分类

```text
.
├── skills/                     # AI Agent Skills（适配 Antigravity / Claude Code / Cursor / Codex）
│   └── ecommerce-voc-analysis/ # 电商评论 VOC 深度选品洞察 Skill（HTML + Markdown 双输出）
├── extensions/                 # 浏览器扩展程序（Chrome / Edge / Firefox）
├── apps/                       # 独立桌面端 / Web 软件应用
└── tools/                      # 命令行小工具、数据采集与自动化脚本
```

| 分类 | 目录 | 定位与内容 | 当前状态 |
| :--- | :--- | :--- | :---: |
| **Agent Skills** | [`skills/`](./skills/README.md) | 面向 AI Agent 的模块化 `SKILL.md` 工作流与配套脚本 | 已上线（1） |
| **浏览器扩展** | [`extensions/`](./extensions/README.md) | Chrome / Edge 跨境电商与效率插件 | 规划中 |
| **软件应用** | [`apps/`](./apps/README.md) | 独立运行的桌面端 / Web 工具软件 | 规划中 |
| **脚本与工具** | [`tools/`](./tools/README.md) | 轻量级 Python / Node 自动化脚本与 CLI 工具 | 规划中 |

---

## 已发布项目

### 1. `ecommerce-voc-analysis`（电商评论 VOC 深度洞察 Skill）
> 目录：[`skills/ecommerce-voc-analysis/`](./skills/ecommerce-voc-analysis/SKILL.md)

将爬取的电商商品评论（支持 TikTok Shop / Amazon / Shopify 等平台的 CSV、TSV、JSON、Excel 或直接粘贴文本）一键转化为 **12 模块决策级 VOC 选品报告**，同时输出 **宽屏交互式 HTML（支持内嵌商品主图与月度趋势图）+ 精简版 Markdown**。

- **代码清洗与精确统计**：Python 脚本自动去重、拆解 SKU（颜色/套装 × 尺码）与月度趋势，AI 逐条打标后由代码聚合计数，彻底杜绝大模型算错百分比。
- **评价真实性审计**：自动识别星评不符、未使用即好评、退款争议、安全/卫生隐患及错链评论，给出**调整后好评率**。
- **直接落到选品决策**：差评责任归因（标明可修复性）、供应链 QA 验收清单、3 个差异化切入方向及红绿 Go / No-Go 门槛。
- **零外部依赖**：基于 Python 3 标准库即可开箱即用。

#### 快速安装使用
```bash
# 方式一：通过 skills CLI 一键安装
npx skills add Kyan7qbiz/ecom-ai-toolkit

# 方式二：手动安装（适用于 Antigravity / Claude Code / Cursor 等）
# 将 skills/ecommerce-voc-analysis 复制到 ~/.agents/skills/（全局生效）或项目目录 .agents/skills/
```

---

## 仓库规范

- 每个独立项目按类型放入对应分类目录（`skills/`、`extensions/`、`apps/`、`tools/`），并附带独立的 `README.md` 或 `SKILL.md`。
- `.gitignore` 已默认屏蔽原始评论数据（`*.csv` / `*.xlsx`）与生成的临时报告文件，避免误提交敏感数据。
