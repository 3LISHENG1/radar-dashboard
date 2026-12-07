# 定时自动刷新（Windows 计划任务）

已在本机注册计划任务 **`RadarDashboardRefresh`**，每 2 小时运行一次 `scripts/refresh.py`。

## 机制

```
Windows 计划任务(每2h) → refresh.py → 读 config.json → 对每个 board:
   1) pre_command 取数（你的抓取脚本，可空）
   2) 若是 csv/xlsx → normalize.py 归一化成标准 JSON
   3) render.py 渲染成 HTML → 输出到 radar-output/
日志：radar-output/logs/refresh-YYYYMM.log
```

## 取数：默认用内置 fetch.py

`config.json` 已默认把 `pre_command` 指向 `scripts/fetch.py`（`{python}` 会替换为当前解释器路径），开箱即用：

- hot → `fetch.py --kind hot`：默认 **Bing 搜索结果量**（国内直连、免代理），产品表 `assets/products-catalog.json`。`config.json` 的 `hot_source` 可为 `bing`(默认)/`hn`(Hacker News，需代理)。
- intel → `fetch.py --kind intel`（额度清单 `assets/offers-catalog.json` + 官网探活）

**扩展数据**：往 `assets/products-catalog.json` 加 AI 产品、往 `assets/offers-catalog.json` 加额度条目即可，下次刷新自动生效。

## 换用自己的抓取脚本

若要换成你自己的取数命令，编辑 `config.json` 里对应 board：

```json
{
  "name": "intel",
  "template": "intel",
  "pre_command": "python C:/your/fetch_deals.py --out %USERPROFILE%/.claude/skills/radar-dashboard/radar-output/raw-intel.json",
  "input": "radar-output/raw-intel.json",
  "output": "radar-output/intel.html"
}
```

- `pre_command`：你的取数命令；每 2 小时先执行它，把最新数据写出来。
- `input`：取数产出的数据文件（相对技能目录或绝对路径）。
  - `.json`：须符合 `references/data-schema.md`（顶层有 `type`）。
  - `.csv/.xlsx`：自动经 `normalize.py` 归一化，`normalize_kind` 设为 `intel` 或 `words`/`ranking`。
- `output`：渲染出的 HTML 路径。
- 相对路径都基于技能目录（如 `%USERPROFILE%\.claude\skills\radar-dashboard\`）。
- 想加更多看板：往 `boards` 数组里加对象即可。

## 代理 / 境外源（hot 需要）

hot 用 Hacker News（境外站点），本机直连可能不通。`fetch.py` 支持代理，优先级：
环境变量 `HTTPS_PROXY`/`HTTP_PROXY` → `config.json` 的 `"proxy"` → 系统代理。

自检（列出本机代理端口，并逐个测试能否连通 HN）：

```bash
python scripts/fetch.py --check
```

若某个 `127.0.0.1:端口` 显示 OK，就写进 `config.json`：`"proxy": "http://127.0.0.1:7890"`（本机已探测到 7890 开放，常见为 Clash 混合端口）。
注意：**Clash 需有可用的海外节点**——只开端口但节点不通时，HN 仍会超时。`intel` 的额度清单是静态的，不依赖外网，不受影响。

## 常用命令

```bash
# 手动跑一次整条流水线
python scripts/refresh.py

# 查看任务
powershell -NoProfile -Command "Get-ScheduledTaskInfo -TaskName RadarDashboardRefresh"
schtasks /Query /TN RadarDashboardRefresh /V /FO LIST

# 立即测试一次
powershell -NoProfile -Command "Start-ScheduledTask -TaskName RadarDashboardRefresh"

# 改间隔（例：每 4 小时；重新注册）
powershell -NoProfile -File scripts/setup_task.ps1 -Hours 4

# 删除任务
powershell -NoProfile -File scripts/remove_task.ps1
```

## 注意

- 任务以**当前用户身份**运行，需该用户登录后台才触发（Win11 交互式令牌）。若要求“未登录也运行”，需改用 S4U/服务账号，另配。
- 取数命令失败时，若旧输入文件还在，会继续用旧数据渲染并在日志标注；取数失败且无输入则跳过该 board。
- 全部成功退出码 0；有失败为 1，可在日志里按 `❌` 排查。
