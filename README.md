# 微信文章下载器

一个功能完整的微信公众号文章下载工具，支持单篇和批量下载，多种格式导出。

## 功能特性

- **单篇下载**：输入文章链接，下载为 DOCX、HTML 或 Markdown 格式
- **批量下载**：支持多种批量下载方式
  - 输入公众号历史消息链接，批量下载所有文章
  - 从TXT文件导入多个链接进行批量下载
  - 支持逗号分隔的多个链接
  - 支持多行文本输入多个链接
- **格式转换**：支持导出为 DOCX（保留样式和图片）、HTML（保留原样式）、Markdown（适合做笔记）
- **图片本地化**：自动下载文章中的图片并替换链接，解决防盗链问题
- **GUI图形界面**：使用tkinter构建的简洁易用图形界面，非技术人员也能轻松使用
- **下载路径自定义**：用户可自定义下载目录，支持手动选择
- **多行输入支持**：支持在输入框中输入多行链接，方便批量操作
- **便携打包**：支持打包成exe文件，解压即用，无需安装环境

## 安装依赖

```bash
pip install -r requirements.txt
```



## 使用方法

### 直接运行

```bash
python main.py
```

### 打包成exe

```bash
# 安装PyInstaller
pip install pyinstaller

# 打包应用
pyinstaller --windowed --onefile --name="WeChat_Article_Downloader" main.py
```

或运行打包脚本：
```bash
./build.bat
```

## 开发说明

### 项目结构

```
wechat_downloader/
├── main.py                 # 主程序入口
├── downloader/             # 下载相关模块
│   ├── __init__.py
│   ├── article_downloader.py    # 文章下载核心模块
│   ├── image_handler.py         # 图片处理模块
│   ├── format_converter.py      # 格式转换模块
│   └── batch_downloader.py      # 批量下载模块
├── gui/                    # GUI界面模块
│   ├── __init__.py
│   └── main_window.py      # 主窗口界面
├── utils/                  # 工具函数
│   ├── __init__.py
│   └── helpers.py          # 辅助函数
├── requirements.txt        # 依赖包列表
├── wechat_downloader.spec  # PyInstaller配置文件
├── build.bat               # Windows打包脚本
└── README.md
```

### 核心功能模块

1. **ArticleDownloader**: 负责下载单篇微信文章
2. **ImageHandler**: 处理文章中的图片，下载到本地并替换链接
3. **FormatConverter**: 将内容转换为不同格式（DOCX、HTML、Markdown），已移除PDF格式以减少依赖
4. **BatchDownloader**: 批量下载公众号历史文章，支持多种输入格式
5. **MainWindow**: tkinter GUI界面，提供友好的用户交互体验

## 注意事项

- 由于微信的反爬机制，批量下载历史消息功能可能需要更复杂的实现
- 项目已移除PDF格式支持，改为DOCX格式以减少依赖和提高兼容性
- 请遵守相关网站的使用条款，合理使用本工具

## 打包说明

使用PyInstaller打包时，会生成独立的exe文件，包含所有依赖项，可直接分发使用。

## 许可证

此项目仅供学习交流使用，请勿用于商业用途或非法用途。