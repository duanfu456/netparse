# netparse AI 集成配置完整示例

> schema（CLI）与 mcp-serve（MCP 服务）两条路的完整配置。按你的场景抄对应段即可。

---

## 一、前置：确认安装形态

| 场景 | 安装命令 | 验证 |
|---|---|---|
| 有 Python | `pip install py-netparse` | `netparse --version` |
| 有 Python + 要 MCP | `pip install "py-netparse[mcp]"` | `netparse mcp-serve --help` |
| 无 Python（Windows） | 拷贝 `netparse.exe`（CLI）或 `netparse-mcp.exe`（MCP）到任意目录 | `netparse.exe --version` |

模板路径无特殊要求（相对/绝对均可）；模板带 `[python_file]` 时配套 `.py` 放模板同目录。

---

## 二、CLI 方式：`netparse schema`（人工喂数据给 AI）

### 2.1 基本用法

```bash
# 只看模板结构（不解析配置）
netparse schema syslog-huawei.np

# 带样本值（推荐——AI 看真实样例理解更快）
netparse schema syslog-huawei.np 日志样本.log --sample

# 老设备 GBK 编码
netparse schema syslog-huawei.np 日志.log --sample --encoding gbk
```

### 2.2 输出形态（stdout 纯 JSON，可直接落盘）

```bash
netparse schema syslog-huawei.np 日志.log --sample > schema.json
```

```json
{
  "Commands": {
    "desc": "操作指令",
    "fields": {
      "Time":    {"type": "str", "desc": "时间", "sample": "2026-03-20 08:43:08"},
      "Host":    {"type": "str", "desc": "主机名", "sample": "SNBJI-MC-CMNET-SR01"},
      "Command": {"type": "str", "desc": "指令", "sample": "display ospf peer"},
      "_file":   {"type": "str", "desc": "来源文件", "sample": "log_17_20260325.log"}
    }
  },
  "Interfaces": { "...": "同形态" }
}
```

### 2.3 给 AI 的标准两步（prompt 模板）

```
第一步：netparse schema syslog-huawei.np 日志.log --sample > schema.json
第二步：netparse parse syslog-huawei.np 日志.log --json > data.json

喂给 AI 的 prompt：
"以下是字段说明书（schema.json）和解析结果（data.json），
请统计哪些 BGP 邻居处于 Established 状态并按 AS 号分组。"
```

**为什么不直接给 .np 模板原文**：schema 只含 AI 需要的字段说明（≈123 tokens），
模板原文含正则/测试段（≈1195 tokens）——9.7 倍差价，且 AI 消费数据用不到正则。

### 2.4 Node/Java 程序调用（spawn 桥接）

```javascript
// Node：spawn CLI 拿 JSON
const { execFileSync } = require("child_process");
const schema = JSON.parse(execFileSync(
  "netparse", ["schema", "syslog-huawei.np", "日志.log", "--sample"]));
const data = JSON.parse(execFileSync(
  "netparse", ["parse", "syslog-huawei.np", "日志.log", "--json"]));
```

```java
// Java：ProcessBuilder + Jackson
Process p = new ProcessBuilder("netparse", "parse",
        "syslog-huawei.np", "日志.log", "--json").start();
// 读 stdout → objectMapper.readValue(...)
```

> 注意：Windows 控制台输出编码是 GBK（含 schema JSON），
> 程序化消费时按 GBK 解码或设 `PYTHONIOENCODING=utf-8` 环境变量。

---

## 三、MCP 方式：`mcp-serve`（AI 自主调用工具）

### 3.1 stdio 形态（本机 AI 客户端，推荐）

Python 环境（pip 装的）：

```json
{
  "mcpServers": {
    "netparse": {
      "command": "netparse",
      "args": ["mcp-serve"],
      "description": "网络设备日志解析器：按模板解析配置/日志为结构化 JSON"
    }
  }
}
```

exe 形态（免 Python 机器，拷 `netparse-mcp.exe` 到任意目录）：

```json
{
  "mcpServers": {
    "netparse": {
      "command": "C:\\Tools\\netparse\\netparse-mcp.exe",
      "args": [],
      "description": "网络设备日志解析器：按模板解析配置/日志为结构化 JSON"
    }
  }
}
```

> WorkBuddy 用户：粘贴到左下角连接器 → 自定义 MCP → 信任后即生效。
> 模板路径相对进程启动目录——建议工具调用时给**绝对路径**最稳。

### 3.2 HTTP 形态（远程 / 多客户端共享）

启动服务（要常驻的机器上）：

```bash
netparse mcp-serve --transport http --host 0.0.0.0 --port 8765
```

客户端配置（参照你 WorkBuddy 里 gonavi 的形态）：

```json
{
  "mcpServers": {
    "netparse": {
      "type": "streamable-http",
      "url": "http://192.168.6.32:8765/mcp",
      "description": "网络设备日志解析器（远程）"
    }
  }
}
```

> 本机环回可免认证；绑 0.0.0.0 对外时建议前置网关加 Bearer token
> （客户端配置里加 `"headers": {"Authorization": "Bearer xxx"}`）。

### 3.3 AI 获得的 4 个工具

| 工具 | 参数 | 说明 |
|---|---|---|
| `parse_schema` | `template` | 字段说明书 JSON（desc/type/key/func） |
| `parse_file` | `template, path, encoding?` | 单文件解析 → 结构化 JSON |
| `parse_glob` | `template, glob, recursive?` | 批量解析 → `{records, stats, errors}` |
| `lint_template` | `template` | 模板体检问题清单 |

典型对话：*"帮我把 E:/logs 里全部日志按 syslog-huawei.np 解析，统计 ospf 相关指令"*
→ AI 自己先 `parse_schema` 看字段 → `parse_glob` 批量解析 → 直接给结论。

---

## 四、两方案怎么选

| | CLI `schema` | MCP `mcp-serve` |
|---|---|---|
| 谁主动 | 人敲命令、人贴结果 | AI 自主调用 |
| 依赖 | 零（核心包就有） | `[mcp]` extra（14 个包，+27MB） |
| 配置面 | 无（命令行即用） | mcp.json 一段 |
| 适用 | 单次问答、脚本集成 | 长期挂着的 AI 工作台 |

**建议**：本机 WorkBuddy 先配 stdio 形态（3.1），一次配置长期受益；
CLI schema（2.3）作为脚本/管道场景的兜底——两者不冲突，可同时存在。

---

## 五、常见坑（实测踩过）

1. **MCP exe 的 stdout 编码**：协议流强制 UTF-8（已内置处理）；
   但 CLI 命令的控制台输出是 GBK——程序化消费按 GBK 解。
2. **模板带 `[python_file]`**：配套 `.py` 必须在模板同目录（随模板分发）。
3. **`[__main__]` 段**：带批量段的模板在 stdio 下每次加载都会执行——
   MCP 工具内部已用 `skip_main=True` 跳过，勿担心。
4. **stdio 模式进程生命周期**：AI 客户端拉起、会话结束自动退出——
   不要试图手动"启动一次 netparse mcp-serve 然后让 AI 连"（stdio 不是这么用的）。
5. **相对路径**：MCP 工具的模板/文件路径相对 AI 客户端进程 cwd——
   传绝对路径最稳。
