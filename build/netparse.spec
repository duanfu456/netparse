# -*- mode: python ; coding: utf-8 -*-
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(SPEC)))
ENTRY = os.path.join(ROOT, 'pyinstaller_entry.py')
CLI_HI = ['netparse.cli', 'netparse.cli.parse', 'netparse.cli.all',
          'netparse.cli.diff', 'netparse.cli.readonly',
          'netparse.cli.route_forms', 'netparse.adapters']
from PyInstaller.utils.hooks import collect_all, collect_submodules
_mcp_datas, _mcp_bins, _mcp_hidden = collect_all('mcp')
_mcp_datas += collect_all('anyio')[0] + collect_all('pydantic')[0] + collect_all('jsonschema')[0]
_mcp_hidden += collect_submodules('anyio') + collect_submodules('pydantic') \
    + collect_submodules('jsonschema') + collect_submodules('starlette') \
    + collect_submodules('uvicorn') + collect_submodules('httpx2')
MCP_HI = CLI_HI + ['netparse.mcp_server'] + _mcp_hidden

a_cli = Analysis(
    [ENTRY],
    pathex=[os.path.join(ROOT, 'src')],
    binaries=[],
    datas=[],
    hiddenimports=CLI_HI,
    excludes=['mcp', 'anyio', 'pydantic', 'pydantic_core', 'uvicorn',
              'starlette', 'pywin32', 'httpx2', 'httpx', 'jsonschema',
              'opentelemetry', 'pyjwt', 'sse_starlette', 'python_multipart',
              'websockets'],
    noarchive=False,
    optimize=0,
)
pyz_cli = PYZ(a_cli.pure)
exe_cli = EXE(
    pyz_cli,
    a_cli.scripts,
    a_cli.binaries,
    a_cli.datas,
    [],
    name='netparse',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    exclude_binaries=False,
)

a_mcp = Analysis(
    [ENTRY],
    pathex=[os.path.join(ROOT, 'src')],
    binaries=_mcp_bins,
    datas=_mcp_datas,
    hiddenimports=MCP_HI,
    excludes=['websockets'],
    noarchive=False,
    optimize=0,
)
pyz_mcp = PYZ(a_mcp.pure)
exe_mcp = EXE(
    pyz_mcp,
    a_mcp.scripts,
    a_mcp.binaries,
    a_mcp.datas,
    [],
    name='netparse-mcp',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    exclude_binaries=False,
)
