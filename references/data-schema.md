# 数据契约（标准 JSON）

`render.py` 只认这里定义的结构。来源数据（JSON / CSV / Excel / 截图整理 / 联网）都先标准化成这个结构再渲染。

顶层必须含 `"type"`：`"hot"`（热点雷达）或 `"intel"`（情报雷达）。

---

## 一、hot 热点雷达

```json
{
  "type": "hot",
  "meta": {
    "title": "7天热门产品",
    "period": "近7天 · 字号随热度加权，点击可穿透推文",
    "updated": "2026-11-29 22:10"
  },
  "stats": [
    { "label": "追踪高价值领域博主", "value": "296", "unit": "位", "icon": "user", "sub": "覆盖 12 个 AI 赛道" }
  ],
  "words": [
    { "text": "Claude", "weight": 100, "color": "#c4b5fd" }
  ],
  "ranking": [
    { "rank": 1, "name": "Claude", "tag": "大语言模型", "desc": "Anthropic 旗舰大模型…", "mentions": 1018 }
  ]
}
```

| 字段 | 说明 |
|---|---|
| `meta.title` | 页面主标题 |
| `meta.period` | 标题后灰字说明（可选） |
| `meta.updated` | 页脚“数据更新时间” |
| `stats[]` | 顶部统计卡，2~4 张 |
| `stats[].icon` | `user` / `bolt` / `target` / `eye` / `star` / `trend` / `plus` / `dollar` / `clock` / `bookmark` |
| `stats[].sub` | 副说明，允许内联 HTML，如 `有效 <span class="hl">1,689</span>` |
| `words[]` | 词云词条，`weight` 越大字越大（相对值即可） |
| `words[].color` | 可选，十六进制色；不填按调色板循环 |
| `ranking[]` | 右侧榜单，`rank` 决定金银铜 |
| `ranking[].mentions` | 次数，展示为“N 次提及” |

---

## 二、intel 情报雷达

```json
{
  "type": "intel",
  "meta": {
    "title": "当前有效情报",
    "scan_interval": "每 2 小时自动扫描",
    "updated": "11/22 06:07 · AI 34 条 · VPS/云 33 条 · 已归档 0 条",
    "footer": "DEAL RADAR · 情报仅供参考，请以官方活动页为准"
  },
  "stats": [
    { "label": "今日新增", "value": "80", "icon": "plus" },
    { "label": "已验证最高价值", "value": "$150,000", "icon": "dollar" },
    { "label": "14 天内截止", "value": "4", "icon": "clock" },
    { "label": "已收藏 / 领取", "value": "0", "icon": "bookmark" }
  ],
  "spotlight": {
    "title": "AWS Activate 最高 $200,000 初创额度",
    "badge": "待核实",
    "value": "$200,000",
    "desc": "面向初创企业，提供最高 $200,000 的云额度……",
    "source": "金额来自来源标注"
  },
  "filters": ["今日最新", "价值排行", "AI专区", "VPS / 云安区", "软件专区", "即将截止", "已结束档案", "我的收藏"],
  "items": [
    {
      "category": "VPS · 云服务",
      "tags": ["免费试用", "已验证"],
      "title": "AWS Free Tier 新用户最高 $200 额度（6个月）",
      "value": "$200",
      "value_label": "实际价值",
      "region": "全球",
      "deadline": "未公布",
      "verified_at": "11/22 06:09",
      "desc": "新 AWS 账号注册即得 $100 额度……",
      "conditions": "仅限全新 AWS 客户；需绑卡验证……",
      "warning": "6 个月或额度用尽账号自动关闭……",
      "status": "已领取",
      "collected": false,
      "url": "https://aws.amazon.com/free/"
    }
  ]
}
```

| 字段 | 说明 |
|---|---|
| `spotlight` | 置顶大情报卡，可省略 |
| `spotlight.badge` | 含“核实”→ 琥珀色，否则绿色 |
| `filters[]` | 筛选 chips 文案 |
| `items[].category` | 分类，影响卡片左侧色条：含 AI→紫，含 云/VPS/服务→蓝，含 软件/工具→绿 |
| `items[].tags[]` | 徽章。含“验证”→绿，含“核实”→琥珀，含“免费/试用”→蓝，含“领取/收藏”→灰，其余紫 |
| `items[].value` | 原样字符串（`$200`、`免费`…） |
| `items[].warning` | 非空则显示琥珀色风险提示条 |
| `items[].status` / `collected` | 状态与收藏态 |
| `items[].url` | “去官方活动页”按钮链接 |

**筛选逻辑**：chips 点击时按 `category`/`tags` 关键词匹配；`即将截止`=有截止日期；`已结束档案`=status 含“结束”；`我的收藏`=collected；`价值排行`=按 value 数值倒序。

---

## 三、标准化来源数据

- **CSV / Excel**：用 `scripts/normalize.py`（见其 `--help`），表头中英文均可，`tags` 多值用 `|`、`、`、`,` 分隔。
- **截图 / 文本 / 网页**：由 Claude 读懂后直接按上面 schema 手写 JSON。
- **联网补充**：用 WebSearch/WebFetch 搜索核实，补进来的条目在 `tags` 加 `待核实` 或 `spotlight.badge` 写 `待核实`。
- 缺的字段直接省略，不要写 `null`；数字类 `value` 一律用字符串原样保留（`2,617`、`$200`）。
