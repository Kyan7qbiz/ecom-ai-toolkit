# ecom-ai-toolkit — 跨境电商 AI Skills、浏览器扩展与工具合集

[English](./README.md) | 简体中文

个人开发的 **AI Agent Skills**、**浏览器扩展程序**、**独立软件应用** 与 **自动化工具脚本** 统一归档仓库，聚焦跨境电商数据分析、选品调研与日常提效工作流。

---

## 仓库目录分类

```text
.
├── skills/                     # AI Agent Skills（适配 Antigravity / Claude Code / Cursor / Codex）
│   ├── ecommerce-voc-analysis/ # 电商评论 VOC 深度选品洞察 Skill（HTML + Markdown 双输出）
│   ├── tk-ugc-creator/         # 欧美 TikTok 带货真人达人建角与定妆资产工坊 Skill
│   └── shopify-brick-seo-title/# Shopify 积木独立站 SEO 标题优化、IP 脱敏与 100 分制跑分 Skill
├── extensions/                 # 浏览器扩展程序（Chrome / Edge / Firefox）
├── apps/                       # 独立桌面端 / Web 软件应用
└── tools/                      # 命令行小工具、数据采集与自动化脚本
```

| 分类 | 目录 | 定位与内容 | 当前状态 |
| :--- | :--- | :--- | :---: |
| **Agent Skills** | [`skills/`](./skills/README.md) | 面向 AI Agent 的模块化 `SKILL.md` 工作流与配套脚本 | 已上线（3） |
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
# 将 skills/<skill-name> 复制到 ~/.agents/skills/（或 Antigravity 全局 ~/.gemini/config/skills/）
```

### 2. `tk-ugc-creator`（欧美 TikTok 带货真人达人资产工坊 Skill）
> 目录：[`skills/tk-ugc-creator/`](./skills/tk-ugc-creator/SKILL.md)

面向 **欧美 TikTok Shop / UGC 真实带货达人** 的一站式建角与实拍提示词资产工坊，围绕 **人物信息（`.md`）→ 面部生活照 → 贴合人设的真实生活全身照 → 16:9 纯白底非对称人物身份板（三视图 + 生活姿态 + 细节）** 四大核心模板运转。

- **纯粹真实欧美生活原片**：全程锁定自然日光与手机原相机直出（SOOC）质感，彻底拒绝漫剧、动漫、游戏建模、3D CG、影楼棚拍风与 AI 磨皮假人味，且所有出图严禁画面注释文字与 ID 文字块。
- **人设 × 选品 × 口播一体化**：完整输出人物名称、角色句柄、年龄段、性格底色、去公式化生活流英文 Bio、个人兴趣、喜好产品与选品痛点/雷区、美/英/欧口音与物理声线口播特征。
- **左右配饰防镜像双坐标系统**：对单侧痣/疤、偏分发缝、耳饰、腕表、戒指及 TK 惯用持品手同时标注「人物解剖侧 + 镜头画面侧」，彻底杜绝跨镜头与前置自拍左右镜像翻转。
- **提示词直出落盘**：默认一次性将人物完整档案与全部三套中英实拍提示词写入 `<handle>_profile.md`，仅在明确下达出图指令时才调用生图工具。

### 3. `shopify-brick-seo-title`（Shopify 积木独立站 SEO 优化与跑分 Skill）
> 目录：[`skills/shopify-brick-seo-title/`](./skills/shopify-brick-seo-title/SKILL.md)

融合 [`AgriciDaniel/claude-seo`](https://github.com/AgriciDaniel/claude-seo)（`seo-shopify` / `seo-ecommerce` / `seo-page`）规范与积木出海 DTC 实战经验，针对 Shopify 原生 CSV / Matrixify 导出表提供**批量标题优化、IP 脱敏、100 分制跑分及 P0 描述/正文补齐**，全程不动 `Handle`、变体、价格与图片续行。

- **精准公式与零重复**：自动从 `Body (HTML)` 抠取真实品牌、官方货号与颗粒数，严格套用 `品牌 + 官方货号 + 产品名 + 分品类热词 | PCS`，清零相邻重复词与 `LEGO` 违规词。
- **确定性 100 分制 BEFORE vs AFTER 跑分**：按结构、热词、规格、SERP 长度、唯一性、清洁度、合规 7 大维度打分，导出多 Sheet Excel 对比与待复核报告。
- **IP 脱敏与残留 301 排查**：`--desensitize-ip` 一键将非授权车企/影视/`F1`/`Technic` 词改写为安全描述写法，并扫描 `Handle` / `Tags` / `Body` / `Alt` 生成 301 重定向建议。
- **可选 P0 内容扩写**：配套 `enrich_p0_seo.py` 批量生成唯一 `SEO Description` 与 200+ 词结构化 `Body (HTML)`（含 `<h2>`、真实规格表、展示送礼场景与 FAQ）。

---

## 仓库规范

- 每个独立项目按类型放入对应分类目录（`skills/`、`extensions/`、`apps/`、`tools/`），并附带独立的 `README.md` 或 `SKILL.md`。
- `.gitignore` 已默认屏蔽原始评论数据（`*.csv` / `*.xlsx`）与生成的临时报告文件，避免误提交敏感数据。
