# netparse CLI 速用手册（给 AI / 新人的一页纸）

> 完整指南见 `docs/CLI-GUIDE.md`。本页是"拿到就能用"的最小集。
> 安装：`pip install py-netparse`（AI 集成加 `pip install "py-netparse[mcp]"`）；
> 免 Python 机器用 `netparse.exe` / `netparse-mcp.exe`。

## 1. 六个子命令一句话

| 命令 | 干什么 |
|---|---|
| `netparse parse` | 按模板把配置/日志解析成结构化 JSON |
| `netparse schema` | 输出模板字段说明书（字段含义/类型——喂 AI 前先给这个） |
| `netparse lint` | 模板体检（写/改模板后先跑它） |
| `netparse all` | 全量自测（跑目录内全部模板的 `[__main__]` 段） |
| `netparse mcp-serve` | 启动 MCP 服务（AI 客户端接入） |
| `netparse diff / readonly / route-forms` | 生产台账对比 / 只读守卫 / 路由形态校验（需只读语料） |

## 2. 三个最高频场景

### 场景 A：解析一个文件，人看摘要

```bash
netparse parse syslog-huawei.np 日志.log
```

### 场景 B：批量解析 + 过滤 + 出表格（最常用）

```bash
netparse parse syslog-huawei.np \
    --glob "E:/logs/**/*.log" \
    --where "Command contains ospf" \
    --stats --csv ospf.csv \
    --fields "Commands=Time,Host,User,Command,_file"
```

### 场景 C：给 AI 的标准两步（先说明书后数据）

```bash
netparse schema syslog-huawei.np 日志.log --sample > schema.json   # 第一步：字段说明
netparse parse syslog-huawei.np 日志.log --json > data.json        # 第二步：数据
```

## 3. 写完模板的验收闭环

```bash
netparse lint tpl.np                 # ① 结构问题清零
netparse parse tpl.np -t all         # ② 测试段全 PASS（必须有 expect 断言！）
netparse parse tpl.np 日志 --json    # ③ 真机样本核对字段值
```

## 4. 参数速查

### `netparse parse`（全参数）

| 参数 | 作用 |
|---|---|
| `模板` `配置` `[输出]` | 位置参数：模板 / 单文件或目录 / 输出 json 路径或目录 |
| `--json` | stdout 纯 JSON |
| `--glob "<通配>"` | 批量：通配符（`**` 递归），一条命令全量跑批 |
| `--pattern / --recursive` | 目录扫描匹配与下钻 |
| `--encoding gbk` | 文件编码（老设备） |
| `--where "字段 contains 值"` / `--where "字段=值"` | 记录过滤 |
| `--fields "集合=字段1,字段2"` | 输出字段白名单（Key 自动保留） |
| `--stats` | stderr 统计摘要 |
| `--csv 路径` | 第一个 list 集合出 CSV |
| `--selftest` / `-t [NN]` | 跑 `[__main__]` / `[__test__.NN]` 段 |
| `--mask-value 串` / `--no-mask-heuristic` | 脱敏控制 |

### `netparse schema`

| 参数 | 作用 |
|---|---|
| `模板` `[配置]` | 模板路径；给配置可取样例值 |
| `--sample` | 附带每个字段的真实样本值（AI 理解更快） |

### `netparse mcp-serve`

| 参数 | 作用 |
|---|---|
| `--transport stdio` | 默认，本机 AI 客户端（WorkBuddy/Claude Desktop） |
| `--transport http --port 8765` | 常驻 HTTP 服务（远程/多客户端） |

### `netparse lint`

| 参数 | 作用 |
|---|---|
| `--json` | 问题清单 JSON |
| `--strict` | 有警告也非零退出（CI 门禁） |

## 5. 退出码约定

- `0` 成功；`1` 有失败项（批量模式部分文件失败 / lint 有错误 / 测试段 FAIL）；`2` 参数错误
- **stdout 只放数据**（JSON/摘要），诊断信息一律 stderr——`netparse parse ... --json > out.json` 永远得到干净 JSON

## 6. AI 集成（MCP）

WorkBuddy / Claude 的 mcp.json：

```json
"netparse": { "command": "netparse", "args": ["mcp-serve"] }
```

（免 Python 机器：`"command": "netparse-mcp.exe"`。HTTP 形态：`netparse mcp-serve --transport http --port 8765`。）

AI 获得的 4 个工具：`parse_schema`（字段说明）/ `parse_file`（单文件解析）/ `parse_glob`（批量）/ `lint_template`（模板体检）。
