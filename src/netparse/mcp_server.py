# -*- coding: utf-8 -*-
"""netparse MCP Server：把解析能力暴露为 MCP 工具（AI 集成入口）。

pip install py-netparse[mcp] 后可用：
    netparse mcp-serve                      # stdio（默认，本机 AI 客户端）
    netparse mcp-serve --transport http --port 8765

SDK：MCP Python 2.x（FastMCP 已改名 MCPServer）。
"""
import json
import os
import sys


def build_server():
    """构建 MCPServer 实例并注册 4 个工具（stdio/http 共用，与传输解耦）。"""
    from mcp.server.mcpserver import MCPServer

    m = MCPServer("netparse")

    @m.tool()
    def parse_schema(template: str) -> str:
        """模板字段说明书（desc/type/key/func——AI 理解解析结果的 schema）。"""
        from netparse import parse_template
        colls = parse_template(template, skip_main=True)
        return json.dumps({c.name: c.schema() for c in colls},
                          ensure_ascii=False, indent=2)

    @m.tool()
    def parse_file(template: str, path: str, encoding: str = "utf-8") -> str:
        """按模板解析单个配置/日志文件，返回结构化 JSON。"""
        from netparse import parse_template, run_file
        colls = parse_template(template, skip_main=True)
        r = run_file(colls, path, encoding=encoding)
        return json.dumps(dict(r), ensure_ascii=False, indent=2)

    @m.tool()
    def parse_glob(template: str, glob: str, recursive: bool = True) -> str:
        """按模板批量解析（目录/通配符混传），返回 {records, stats, errors}。"""
        from netparse import parse_template, run_files
        colls = parse_template(template, skip_main=True)
        b = run_files(colls, glob, recursive=recursive, on_error="collect")
        return json.dumps({"records": dict(b.records), "stats": b.stats,
                           "errors": b.errors}, ensure_ascii=False, indent=2)

    @m.tool()
    def lint_template(template: str) -> str:
        """模板体检：正则/引用/结构问题清单（写模板/调试用）。"""
        from netparse import parse_template, lint
        colls = parse_template(template, skip_main=True)
        return json.dumps([{"level": lv, "collection": c, "message": msg}
                           for lv, c, msg in lint(colls)],
                          ensure_ascii=False, indent=2)

    return m


def main(argv=None):
    """netparse mcp-serve 入口：stdio 默认，--transport http 备用。"""
    # MCP 协议流必须 UTF-8：PyInstaller console exe 的 stdout 默认跟随
    # Windows ANSI（cp936），中文 ensure_ascii=False 输出会污染协议流。
    # 2.x SDK 会在自身 session 层再包一层——必须在入口最前面重配。
    import io
    if sys.stdout.encoding and sys.stdout.encoding.lower() not in ("utf-8", "utf8"):
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8",
                                      errors="replace", newline="")
    if sys.stderr.encoding and sys.stderr.encoding.lower() not in ("utf-8", "utf8"):
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8",
                                      errors="replace", newline="")
    import argparse
    ap = argparse.ArgumentParser(prog="netparse mcp-serve")
    ap.add_argument("--transport", choices=["stdio", "http"], default="stdio")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8765)
    args = ap.parse_args(argv)

    try:
        m = build_server()
    except ImportError as e:
        sys.stderr.write(
            "MCP SDK 未安装。请执行：\n"
            "    pip install \"py-netparse[mcp]\"\n"
            "（依赖 mcp>=2.0 及其传输栈）\n")
        return 2

    if args.transport == "stdio":
        try:
            m.run(transport="stdio")
        except SystemExit:
            raise
        except BaseException as e:
            import traceback
            traceback.print_exc(file=sys.stderr)
            sys.stderr.write("[mcp-server] 异常退出: %r\n" % e)
            return 1
    else:
        m.settings.host = args.host
        m.settings.port = args.port
        m.run(transport="streamable-http")
    return 0


if __name__ == "__main__":
    sys.exit(main())
