# -*- coding: utf-8 -*-
"""PyInstaller 打包入口：转发到 netparse.cli.main（等价 python -m netparse）。"""
import os
import sys

# PyInstaller onefile 模式：src 目录打进 _MEIPASS 或随包资源
# 我们把整个 netparse 包作为依赖打进 exe（hiddenimports 保证子模块收集）
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])) if getattr(sys, 'frozen', False) else os.path.dirname(__file__), 'src'))

from netparse.cli import main  # noqa: E402

if __name__ == "__main__":
    if hasattr(sys, "_MEIPASS"):
        # frozen 环境：把 src 根也挂上（模板默认路径查找用）
        sys.path.insert(0, sys._MEIPASS)
    sys.exit(main())
