---
name: radar-dashboard
description: >-
  把数据渲染成深色「情报看板」HTML（单个自包含文件）。两套模板：热点雷达（统计卡 + 词云 + 7天产品榜）
  和情报雷达（统计卡 + 置顶情报 + 情报卡片流，含分类筛选/徽章/截止跟踪/收藏）。
  当用户说「生成情报看板 / 热点雷达 / 羊毛雷达 / 额度情报看板 / 词云看板 / 产品榜 / deal radar / dashboard」
  或给出一批数据（CSV/Excel/JSON/截图/网址）想做成这种看板时使用。
---

# 情报看板雷达

把数据渲染成截图风格的深色看板，输出**单个自包含 HTML**（CSS/JS/数据全内联，可离线双击查看，也可直接部署）。
两套模板共用一套视觉设计系统：

- **hot（热点雷达）**：顶部统计卡 + 彩色词云 + 7 天产品榜（金银铜）
- **intel（情报雷达）**：统计卡 + 置顶情报 + 情报卡片流（分类色条 / 徽章 / 风险提示 / 截止跟踪 / 收藏忽略）

数据来源：**用户提供为主 + 联网补充**。缺失或需核实的条目，补上后标「待核实」。

## 目录

```
radar-dashboard/
├─ SKILL.md
├─ config.json                   # 定时刷新配置（boards：pre_command/input/template/output）
├─ references/
│  ├─ data-schema.md             # 两种看板的标准 JSON 契约（写数据前必看）
│  ├─ design-system.md           # 配色/组件规范（改版式时看）
│  └─ automation.md              # 定时自动刷新（Windows 计划任务）说明
├─ assets/                       # styles.css / wordcloud.js / 两套模板 / 示例数据 / 取数目录
│  ├─ products-catalog.json      # AI 产品表（hot 取数用，可增删）
│  └─ offers-catalog.json        # 额度情报清单（intel 取数用，可增删）
└─ scripts/
   ├─ render.py                  # 标准 JSON + 模板 → 自包含 HTML
   ├─ normalize.py               # CSV/Excel → 标准 JSON（可选）
   ├─ fetch.py                   # 取数：hot 用 HN 讨论量 / intel 读清单+探活
   ├─ refresh.py                 # 定时流水线：取数→归一化→渲染→日志
   ├─ setup_task.ps1             # 注册 Windows 计划任务（默认每 2 小时）
   └─ remove_task.ps1            # 删除计划任务
```

## 什么时候用

- 用户想把一批「情报 / 额度 / 羊毛 / 热点产品 / 关键词」做成可视化看板；
- 用户给了 CSV / Excel / JSON / 截图 / 网页，希望整理成深色看板；
- 用户要「词云 + 榜单」或「可筛选的情报卡片流」。

## 工作流程

1. **定模板**：判断要 `hot`、`intel`，还是两套都要。不确定就问一句。
2. **取数据**：
   - 用户给了文件：`.csv/.xlsx` 用 `scripts/normalize.py` 洗；`.json` 直接校验；截图/文本/网址 → 读懂后按 `references/data-schema.md` 手写 JSON。
   - 缺字段 / 要最新 / 需核实：用 WebSearch / WebFetch 补充，补进来的 `tags` 标「待核实」。
   - 完全没有数据：直接用内置示例演示（下方命令省略 `--data` 即可）。
3. **写标准 JSON**：严格按 `references/data-schema.md`，存到工作目录 `./radar-output/data-<type>.json`。
   - 统计卡（`stats`）要按真实数据算好数值；别留空导致顶部空档。
4. **渲染**：运行 `render.py`（见命令）。
5. **交付**：告诉用户产物路径；简述数据里哪些是待核实 / 示例。

## 命令

在 skill 目录下执行（或把脚本路径写全）。`$SKILL` = 本技能目录。

```bash
# 用内置示例先看效果（无需数据）
python "$SKILL/scripts/render.py" --template hot   --out ./radar-output/hot.html
python "$SKILL/scripts/render.py" --template intel --out ./radar-output/intel.html

# 用自己的标准 JSON 渲染
python "$SKILL/scripts/render.py" --template intel --data ./radar-output/data-intel.json --out ./radar-output/intel.html

# CSV/Excel 先标准化（表头中英文均可，tags 用 | 、 , 分隔）
python "$SKILL/scripts/normalize.py" --kind intel   --input deals.csv  --out ./radar-output/data-intel.json
python "$SKILL/scripts/normalize.py" --kind words   --input words.csv  --out ./radar-output/data-hot.json
python "$SKILL/scripts/normalize.py" --kind ranking --input rank.csv   --out ./radar-output/data-hot.json
```

- `--data` 省略 → 用内置示例数据
- `--out` 省略 → `./radar-output/<template>.html`
- 渲染后可用浏览器直接打开该 HTML 预览

## 默认取数（fetch.py，无需 API Key）

内置 `scripts/fetch.py` 自动取数，零依赖：

```bash
python scripts/fetch.py --kind hot   --out radar-output/raw-hot.json
python scripts/fetch.py --kind intel --out radar-output/raw-intel.json
```

- `hot`：默认用 **Bing 搜索结果量**（国内直连、免代理、可无人值守自动跑）作各 AI 产品热度 → 词云/榜单。`config.json` 的 `hot_source` 可选 `bing`（默认）或 `hn`（Hacker News，需能访问外网/代理）。产品清单在 `assets/products-catalog.json`。
- `intel`：读 `assets/offers-catalog.json`，并发探测官网可达性并刷新时间 → 情报流；金额为参考值、以官网为准。
- 失败自动用**上次成功缓存**（`radar-output/cache/`），无缓存才回退示例并在页脚标注 ⚠。
- 输出即符合 `references/data-schema.md`，可直接 `render.py`。

> 局限：X/推特全量数据需付费 API；hot 的 Bing 结果量是"搜索热度"近似、非精确提及数。额度情报靠「清单+探活」，新情报需往 `offers-catalog.json` 加。若日后有更强数据源，替换 `fetch.py` 逻辑即可（输出同结构 JSON）。

## 即时联网抓取（Claude 搜索，不受本机网络影响）

除定时脚本外，也可让 Claude 直接抓：用户说「更新热点雷达」时，用 WebSearch / WebFetch 实时检索各 AI 产品热度/免费额度，按 data-schema 生成 JSON 再 `render.py`。该检索跑在服务器侧，**本机被墙也能用**（适合手动即时刷新；无人值守定时仍用 fetch.py + Bing）。

## 输出

```
radar-output/
├─ data-intel.json
├─ intel.html      # 单个自包含文件，双击即看
└─ hot.html
```

## 定时自动刷新（可选）

需要「每隔一段时间自动更新」时，用 `scripts/refresh.py` + Windows 计划任务：

- 配置 `config.json`：每个 board 设 `pre_command`（取数脚本，可空）、`input`（数据文件）、`template`、`output`。
- `python scripts/refresh.py` 手动跑一遍：先执行取数 → csv/xlsx 自动归一化 → 渲染 → 写日志 `radar-output/logs/`。
- `powershell -NoProfile -File scripts/setup_task.ps1 -Hours 2` 注册每 2 小时自动跑；`remove_task.ps1` 删除。
- 详见 `references/automation.md`。注意：任务以当前用户身份、登录时触发；数据新鲜度取决于取数脚本。

## 数据规则（要点）

- 顶层 `type` 必须是 `hot` 或 `intel`；详细字段见 `references/data-schema.md`。
- 数字类 `value` 一律**字符串原样**（`2,617`、`$200`、`免费`），不要转成数字。
- 缺字段直接省略，不写 `null`。
- `tags` 决定徽章颜色：含「验证」绿 /「核实」琥珀 /「免费/试用」蓝 /「领取/收藏」灰 / 其余紫。
- `category` 决定卡片色条：含 AI 紫 / 云·VPS·服务 蓝 / 软件·工具 绿。
- 联网补来、未核实的条目标「待核实」。

## 局限（如实告知用户）

- 这是**按需生成的静态看板**，不会自己 7×24 运行或定时刷新；如需「每 2 小时自动更新」，要另配定时任务（cron / 计划任务 / GitHub Actions）重新跑 `render.py`。
- X/Twitter 全量推文无法直接获取，词云权重以用户数据或联网近似为准；额度类情报需以官方活动页为准。

## 改版式

配色 / 组件 / 加新组件：见 `references/design-system.md`，改 `assets/styles.css`（主题变量集中在 `:root`）。词云算法在 `assets/wordcloud.js`。
