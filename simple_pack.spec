# -*- coding: utf-8 -*-
"""
PyInstaller 打包配置文件 - 简化版
用于将微信文章下载器打包成exe文件
"""

# 基本打包配置
a = Analysis(
    ['main.py'],
    pathex=['.'],
    binaries=[],
    datas=[
        # 包含必要的数据文件
        ('downloader', 'downloader'),
        ('gui', 'gui'),
        ('utils', 'utils'),
    ],
    hiddenimports=[
        'bs4',
        'bs4.dammit',
        'bs4.builder._html5lib',
        'bs4.builder._htmlparser',
        'bs4.builder._lxml',
        'requests',
        'lxml',
        'lxml.etree',
        'lxml._elementpath',
        'lxml.html',
        'markdownify',
        'cssselect',
        'python-docx',
        'docx',
        'docx.enum.text',
        'docx.shared',
        'PIL',
        'PIL.Image',
        'urllib3',
        'urllib3.util.retry',
        'urllib3.connectionpool',
        'urllib3.poolmanager',
        'urllib3.response',
        'urllib3.contrib',
        'urllib3.contrib.pyopenssl',
        'idna',
        'chardet',
        'certifi',
        'charset_normalizer',
        'charset_normalizer.assets',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=None,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=None)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='WeChat_Article_Downloader',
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