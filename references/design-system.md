# 视觉设计系统

改版式 / 加组件时看这里。所有样式集中在 `assets/styles.css`，通过 CSS 变量控制主题。

## 颜色令牌（`:root`）

| 变量 | 值 | 用途 |
|---|---|---|
| `--bg` | `#0b0d12` | 页面背景 |
| `--card` / `--card-2` / `--card-3` | `#141821` / `#171c27` / `#1b2130` | 卡片层次 |
| `--border` / `--border-soft` | `#232838` / `#1c2231` | 边框 |
| `--text` | `#e6e8ee` | 正文 |
| `--muted` / `--muted-2` | `#8b90a0` / `#5c6376` | 次要 / 更弱 |
| `--accent` | `#7c5cff` | 主色（紫/靛蓝） |
| `--accent-2` | `#5b8cff` | 次主色（蓝） |
| `--green` | `#4ade80` | 价值 / 成功 |
| `--amber` | `#fbbf24` | 待核实 / 提醒 |
| `--radius` | `14px` | 圆角 |

改主题：直接改 `:root` 里的变量即可全局生效（例如换品牌色改 `--accent`）。

## 组件清单

- `.stat-row` / `.stat-card`：顶部统计卡（图标 + 标签 + 大数字 + 副说明）
- `.panel` / `.panel-head`：内容面板
- `.cloud-wrap` + `<canvas id="cloud">`：词云容器（420px 高）
- `.rank-list` / `.rank-item` / `.rank-badge`：排行榜（前 3 金银铜自动）
- `.badge.green|amber|blue|gray|purple`：徽章
- `.chip-row` / `.chip`（`.active`）：筛选 chips
- `.spotlight`：置顶情报卡
- `.intel-card`（`.cat-ai|.cat-vps|.cat-soft` 左侧色条）/ `.intel-*`：情报卡
- `.btn`（`.primary|.ghost|.link`）：按钮

## 字体

`--font` = `"PingFang SC","Microsoft YaHei",...,system-ui`。中文优先雅黑/PingFang，跨平台可读。

## 词云

`assets/wordcloud.js` 是自研零依赖 canvas 实现（阿基米德螺旋 + AABB 碰撞）：
- 主词居中、`weight` 越大字越大，配色循环调色板，带轻微发光
- 容器尺寸随父级自适应，窗口 resize 会重排
- canvas 不可用时前端自动降级为 CSS 字号标签云（`#cloud-fallback`）
- 调参入口：`renderWordCloud(canvas, words, { maxWords, maxFont, minFont })`

## 响应式

- `.grid-2` 在 ≤860px 变单列；≤560px 缩小字号与词云高度。

## 加新组件

1. 在 `styles.css` 用现有变量写样式，保持圆角 14px / 细边框 / 深色渐变卡片的统一质感；
2. 模板里用 `document.createElement` 生成，类名复用 `.badge`、`.btn` 等；
3. 颜色一律走变量，别写死十六进制（词云调色板除外）。
