@echo off
echo 正在打包微信文章下载器...

REM 安装依赖
pip install -r requirements.txt

echo 尝试打包应用...
pyinstaller --onefile --windowed --name="WeChat_Article_Downloader" ^
    --hidden-import=bs4 --hidden-import=requests --hidden-import=lxml --hidden-import=python-docx ^
    --hidden-import=markdownify --hidden-import=docx main.py

if %ERRORLEVEL% EQU 0 (
    echo 打包成功！
    echo 可执行文件位于 dist 文件夹中
) else (
    echo 打包失败，尝试使用spec文件...
    pyinstaller simple_pack.spec
    if %ERRORLEVEL% EQU 0 (
        echo 打包成功！
        echo 可执行文件位于 dist 文件夹中
    ) else (
        echo 打包失败，请检查错误信息
    )
)

pause