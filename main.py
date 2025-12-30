#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
微信文章下载器
支持单篇和批量下载微信公众号文章
可导出为PDF、HTML、Markdown格式
"""

import os
import sys
from gui.main_window import main


def setup_directories():
    """创建必要的目录"""
    # 只创建temp目录，output和images目录按需创建
    dirs_to_create = ['temp']
    for dir_name in dirs_to_create:
        os.makedirs(dir_name, exist_ok=True)


if __name__ == "__main__":
    # 创建必要的目录
    setup_directories()
    
    # 启动GUI应用
    main()