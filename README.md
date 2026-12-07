# Radar Dashboard · AI 情报看板

**简体中文** | [English](README.en.md)

[![Deploy](https://github.com/3LISHENG1/radar-dashboard/actions/workflows/pages.yml/badge.svg)](https://github.com/3LISHENG1/radar-dashboard/actions/workflows/pages.yml)
[![Live Demo](https://img.shields.io/badge/Live%20Demo-online-4ade80?logo=github)](https://3LISHENG1.github.io/radar-dashboard/)
[![GitHub stars](https://img.shields.io/github/stars/3LISHENG1/radar-dashboard?style=social)](https://github.com/3LISHENG1/radar-dashboard/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/3LISHENG1/radar-dashboard?style=social)](https://github.com/3LISHENG1/radar-dashboard/network/members)

把数据渲染成**深色、单文件、自包含的 HTML 看板**。一套设计系统，两套模板：

- 🔥 **热点雷达（hot）**：统计卡 + 彩色词云 + 7 天产品榜（金银铜）
- 🎁 **情报雷达（intel）**：统计卡 + 置顶情报 + 可筛选情报卡片流（分类色条 / 徽章 / 截止跟踪 / 收藏 / 详情弹层）

产物是**单个 HTML 文件**，CSS/JS/数据全部内联——双击即看、离线可用，也能直接丢到 GitHub Pages 或任意静态服务器。

内置零依赖取数脚本（仅 Python 标准库），默认用 **Bing 搜索结果量** 作 AI 产品热度（国内直连、免代理、可无人值守）；情报雷达内置一份可直接领取的 **AI 模型羊毛清单**（免费层 / 新用户赠额 / 免费模型）。

> 本项目同时是一个 [Claude Code](https://claude.com/claude-code) **Skill**：放进 `~/.claude/skills/radar-dashboard/` 后，说「生成情报看板 / 热点雷达 / 羊毛雷达」即可触发。

## 预览

![演示动图](docs/screenshots/demo.gif)

总览（顶部标签切换两个看板）：

![overview](docs/screenshots/overview.png)

| 热点雷达 | 情报雷达 |
| --- | --- |
| ![hot](docs/screenshots/hot.png) | ![intel](docs/screenshots/intel.png) |

## 特性

- **单文件自包含**：无需后端、无外部依赖，一个 `.html` 拷走就能看。
- **两套模板**：词云 + 榜单（hot）；可筛选卡片流 + 详情弹层（intel）。
- **零依赖取数**（`scripts/fetch.py`，纯标准库）：
  - hot：Bing 搜索结果量（`cn.bing.com`，国内直连）→ 词云 / 榜单；可选切 Hacker News（需代理）。
  - intel：读内置 AI 羊毛清单 `assets/offers-catalog.json` + 并发探活官网。
- **可点击交互**：词云词 / 榜单行 → 打开 Bing 搜索；情报「详情」→ 弹层展示完整信息（额度、地区、截止、领取条件、注意），支持去官网 / 复制链接。
- **数据可换**：支持 CSV / Excel / JSON（`scripts/normalize.py` 归一化）。
- **可选定时刷新**：`scripts/refresh.py` + Windows 计划任务（或 cron / GitHub Actions）。
- **失败兜底**：取数失败自动回退上次缓存，无缓存才用示例数据并标注。

## 目录结构

```
radar-dashboard/
├─ SKILL.md                  # Claude Code Skill 定义（触发词 + 工作流）
├─ config.json               # 定时刷新配置（boards: pre_command / input / template / output）
├─ open_dashboard.bat        # 打开看板总览（Windows）
├─ refresh_and_open.bat      # 刷新数据后打开（Windows）
├─ .gitignore
├─ references/
│  ├─ data-schema.md         # 两种看板的 JSON 契约（写数据前必看）
│  ├─ design-system.md       # 配色 / 组件规范
│  └─ automation.md          # 定时自动刷新说明
├─ assets/
│  ├─ styles.css             # 设计系统（主题变量集中在 :root）
│  ├─ wordcloud.js           # 零依赖 canvas 词云（含点击命中区）
│  ├─ template-hot.html      # 热点雷达模板
│  ├─ template-intel.html    # 情报雷达模板（含详情弹层）
│  ├─ hub.html               # 总览页（标签切换两个看板，可复制为 radar-output/index.html）
│  ├─ products-catalog.json  # hot 取数用的 AI 产品表
│  ├─ offers-catalog.json    # intel 的 AI 羊毛清单（可增删，featured 控制置顶）
│  └─ sample-*.json          # 内置示例数据
├─ scripts/
│  ├─ render.py              # 标准 JSON + 模板 → 自包含 HTML
│  ├─ normalize.py           # CSV/Excel → 标准 JSON
│  ├─ fetch.py               # 取数（hot: Bing/HN；intel: 清单 + 探活）
│  ├─ refresh.py             # 定时流水线：取数 → 归一化 → 渲染 → 日志
│  ├─ setup_task.ps1         # 注册 Windows 计划任务（默认每 2 小时）
│  └─ remove_task.ps1        # 删除计划任务
└─ docs/screenshots/         # 预览图
```

## 快速开始

环境：**Python 3.8+**（仅标准库，无需 `pip install`）。

```bash
git clone https://github.com/<你的用户名>/radar-dashboard.git
cd radar-dashboard

# 1) 用示例数据直接渲染（不联网，先看效果）
python scripts/render.py --template hot
python scripts/render.py --template intel

# 2) 或联网取最新数据再渲染
python scripts/fetch.py  --kind hot   --out radar-output/raw-hot.json
python scripts/fetch.py  --kind intel --out radar-output/raw-intel.json
python scripts/render.py --template hot   --data radar-output/raw-hot.json   --out radar-output/hot.html
python scripts/render.py --template intel --data radar-output/raw-intel.json --out radar-output/intel.html
```

然后用浏览器打开 `radar-output/hot.html` 或 `radar-output/intel.html`。
想要「两个看板一个页面切换」的总览：把 `assets/hub.html` 复制成 `radar-output/index.html`（Windows 下可直接双击 `open_dashboard.bat`）。

## 作为 Claude Code Skill 使用

把整个目录放到 `~/.claude/skills/radar-dashboard/`，然后在 Claude Code 里说：

> 生成情报看板 / 热点雷达 / 羊毛雷达 / 词云看板 / 产品榜

Claude 会读取 `SKILL.md` 的工作流，按 `references/data-schema.md` 组织数据并调用 `render.py` 出图。

## 自定义数据

- **产品表**：`assets/products-catalog.json`（hot 取数用，`{name, q, tag, desc}`）。
- **羊毛清单**：`assets/offers-catalog.json`（intel 用；`category/tags/title/value/region/deadline/url/desc/conditions/warning`，`featured: true` 置顶）。
- **字段契约**：`references/data-schema.md`。
- **换数据源**：改 `config.json` 里对应 board 的 `pre_command`，或直接喂符合契约的 JSON。

## 定时自动刷新（可选）

```bash
# 手动跑一次整条流水线（读 config.json）
python scripts/refresh.py

# Windows：注册 / 删除每 2 小时自动刷新
powershell -NoProfile -File scripts/setup_task.ps1 -Hours 2
powershell -NoProfile -File scripts/remove_task.ps1
```

非 Windows 可用 cron；本仓库还内置了 GitHub Actions（见下），不需要你的电脑在线。

## 在线演示（GitHub Pages）

仓库自带 `.github/workflows/pages.yml`：**每次 push、以及每 2 小时**自动执行「取数 → 渲染 → 发布」，把看板部署到 GitHub Pages：

👉 **https://3LISHENG1.github.io/radar-dashboard/**

- Pages 源为 **GitHub Actions**（Settings → Pages → Build and deployment → Source: **GitHub Actions**）。
- CI 中 hot 默认改走 **Hacker News**（`RADAR_HOT_SOURCE=hn`，公开 API，境外 runner 可用）；本地仍默认 Bing。
- 取数失败会自动回退示例数据并在页脚标注，保证页面不空。
- 提示：GitHub 的计划任务在仓库 60 天无提交后会被自动停用，届时在 Actions 里手动 `Run workflow` 一次即可恢复。

## 已知局限

- hot 的「Bing 结果量」是搜索热度**近似值**，非精确提及数；X/Twitter 全量数据需付费 API。
- intel 的额度/羊毛**以各官网活动为准**，内置清单需自行维护，不保证实时有效。
- 取数依赖网络；境外源（HN / 部分官网）需可访问或配置代理（`config.json` 的 `proxy` 或环境变量 `HTTPS_PROXY`）。

## 许可

[MIT](LICENSE) © 2026
