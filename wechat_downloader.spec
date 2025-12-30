# -*- coding: utf-8 -*-
"""
PyInstaller 打包配置文件
用于将微信文章下载器打包成exe文件
"""

import os
import sys
from PyInstaller.utils.hooks import collect_submodules, collect_data_files, collect_system_data_files

# 收集隐藏导入
hiddenimports = []
hiddenimports += collect_submodules('downloader')
hiddenimports += collect_submodules('gui')
hiddenimports += collect_submodules('utils')
hiddenimports += collect_submodules('bs4')
hiddenimports += collect_submodules('requests')
hiddenimports += collect_submodules('lxml')
hiddenimports += collect_submodules('markdownify')
hiddenimports += collect_submodules('python-docx')
hiddenimports += collect_submodules('docx')

# 收集数据文件
datas = []
datas += collect_data_files('downloader')
datas += collect_data_files('gui')
datas += collect_data_files('utils')

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=['.'],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='wechat_downloader',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # 设置为False以创建GUI应用（无控制台窗口）
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='wechat_downloader',
)