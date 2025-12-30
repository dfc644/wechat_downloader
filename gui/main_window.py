import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import os
from downloader.article_downloader import ArticleDownloader
from downloader.image_handler import ImageHandler
from downloader.format_converter import FormatConverter
from downloader.batch_downloader import BatchDownloader


class DownloadWorker:
    def __init__(self, callback, input_source, format_type, download_path="output"):
        self.callback = callback
        self.input_source = input_source  # 可以是单个链接、多个链接、TXT文件路径等
        self.format_type = format_type
        self.download_path = download_path

    def run(self):
        try:
            # 使用BatchDownloader的解析功能来处理输入
            batch_downloader = BatchDownloader()
            links = batch_downloader.parse_input_links(self.input_source)
            
            if not links:
                self.callback("error", "未能解析到任何有效链接")
                return
            
            if len(links) == 1:
                # 单个链接下载
                self._download_single(links[0])
            else:
                # 批量下载
                self._download_batch(links)
                
        except Exception as e:
            self.callback("error", str(e))

    def _download_single(self, url):
        """下载单篇文章"""
        downloader = ArticleDownloader()
        converter = FormatConverter()
        
        self.callback("progress", "正在下载文章...")
        article_data = downloader.download_article(url)
        
        # 生成安全的文件名
        safe_title = self._sanitize_filename(article_data['title'])
        
        # 为图片创建目录
        if self.format_type == 'docx':
            # 对于docx格式，使用特定的图片目录
            img_dir = f"{self.download_path}/{safe_title}_images"
            image_handler = ImageHandler(download_dir=img_dir)
        elif self.format_type == 'markdown':
            # 对于markdown格式，使用与输出文件相同的目录，并使用扁平结构
            img_dir = self.download_path
            image_handler = ImageHandler(download_dir=img_dir, use_flat_structure=True)
        else:
            # 对于其他格式，使用默认图片目录
            image_handler = ImageHandler()
        
        self.callback("progress", "正在处理图片...")
        processed_html, img_mapping = image_handler.download_images_from_html(
            article_data['content_html'], 
            article_data['title']
        )
        
        output_path = f"{self.download_path}/{safe_title}.{self.format_type}"
        
        self.callback("progress", "正在转换格式...")
        if self.format_type == 'docx':
            # 对于docx格式，需要提供图片路径
            converter.html_to_docx(processed_html, output_path, article_data['title'], base_path=img_dir)
        elif self.format_type == 'html':
            converter.save_as_html(processed_html, output_path, article_data['title'], 
                                 article_data['author'], article_data['publish_time'])
        elif self.format_type == 'markdown':
            md_content = converter.html_to_markdown(processed_html)
            output_path = f"{self.download_path}/{safe_title}.md"
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(f"# {article_data['title']}\n\n")
                f.write(f"作者: {article_data['author']}\n\n")
                f.write(f"发布时间: {article_data['publish_time']}\n\n")
                f.write(md_content)
        
        self.callback("progress", f"下载完成: {output_path}")
        self.callback("finished", {'status': 'success', 'output_path': output_path})

    def _download_batch(self, links):
        """批量下载多篇文章"""
        batch_downloader = BatchDownloader()
        
        self.callback("progress", f"找到 {len(links)} 个链接，开始批量下载...")
        
        # 为批量下载设置图片目录
        if self.format_type == 'docx':
            image_download_dir = os.path.join(self.download_path, "batch_images")
        else:
            image_download_dir = None
        
        results = batch_downloader.batch_download(
            links, 
            output_dir=self.download_path, 
            format_type=self.format_type,
            image_download_dir=image_download_dir,
            callback=self.callback
        )
        self.callback("finished", results)

    def _sanitize_filename(self, filename):
        """清理文件名"""
        import re
        sanitized = re.sub(r'[<>:"/\\|?*]', '_', filename)
        if len(sanitized) > 100:
            sanitized = sanitized[:100]
        return sanitized


class MainWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("微信文章下载器")
        self.root.geometry("800x600")
        
        # 默认下载路径
        self.download_path = "output"
        
        # 创建主框架
        main_frame = ttk.Frame(root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置网格权重
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # 添加下载路径选择区域
        path_frame = ttk.LabelFrame(main_frame, text="下载路径", padding="10")
        path_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.path_var = tk.StringVar(value=self.download_path)
        path_entry = ttk.Entry(path_frame, textvariable=self.path_var, width=60)
        path_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 10))
        
        path_button = ttk.Button(path_frame, text="浏览...", command=self.select_download_path)
        path_button.grid(row=0, column=1, pady=2)
        
        path_frame.columnconfigure(0, weight=1)
        
        # 创建统一下载界面
        self.unified_frame = self.create_unified_download_tab()
        self.unified_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(5, 10))
        
        # 配置frame的行权重
        main_frame.rowconfigure(1, weight=1)
        
        # 创建状态栏框架
        status_frame = ttk.Frame(main_frame)
        status_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(5, 0))
        
        # 状态信息
        self.status_var = tk.StringVar(value="就绪")
        self.status_label = ttk.Label(status_frame, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        self.status_label.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        # 下载目录跳转链接
        self.download_dir_link = tk.Label(status_frame, text="打开下载目录", fg="blue", cursor="hand2")
        self.download_dir_link.pack(side=tk.RIGHT)
        self.download_dir_link.bind("<Button-1>", self.open_download_directory)
        
        # 初始化下载线程变量
        self.download_thread = None
    
    def select_download_path(self):
        """选择下载路径"""
        selected_path = filedialog.askdirectory(initialdir=self.download_path, title="选择下载路径")
        if selected_path:
            self.download_path = selected_path
            self.path_var.set(selected_path)

    def open_download_directory(self, event=None):
        """打开下载目录"""
        import subprocess
        import sys
        
        download_path = self.path_var.get()
        
        try:
            if sys.platform == "win32":
                # Windows系统
                os.startfile(download_path)
            elif sys.platform == "darwin":
                # macOS系统
                subprocess.run(["open", download_path])
            else:
                # Linux系统
                subprocess.run(["xdg-open", download_path])
        except Exception as e:
            messagebox.showerror("错误", f"无法打开下载目录: {str(e)}")

    def create_unified_download_tab(self):
        frame = ttk.Frame(padding="10")
        frame.columnconfigure(0, weight=1)
        
        # 链接输入区域
        input_frame = ttk.LabelFrame(frame, text="链接输入", padding="10")
        input_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        input_frame.columnconfigure(0, weight=1)
        input_frame.rowconfigure(1, weight=1)
        
        # 链接输入框
        ttk.Label(input_frame, text="链接:").grid(row=0, column=0, sticky=tk.W, pady=2)
        
        # 使用Text控件替代Entry控件以支持多行输入
        self.url_text = tk.Text(input_frame, width=60, height=5)
        self.url_text.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(2, 5))
        
        # 滚动条
        url_scrollbar = ttk.Scrollbar(input_frame, orient=tk.VERTICAL, command=self.url_text.yview)
        url_scrollbar.grid(row=1, column=1, sticky=(tk.N, tk.S))
        self.url_text.configure(yscrollcommand=url_scrollbar.set)
        
        # 浏览TXT文件按钮
        browse_button = ttk.Button(input_frame, text="浏览TXT文件", command=self.browse_txt_file)
        browse_button.grid(row=2, column=0, sticky=tk.E, padx=(0, 10), pady=2)
        
        # 提示信息
        ttk.Label(input_frame, text="支持: 单个链接 / 多个链接(每行一个或逗号分隔) / TXT文件路径", 
                 font=("TkDefaultFont", 8)).grid(row=3, column=0, sticky=tk.W, pady=(5, 0))
        
        # 控制按钮区域
        control_frame = ttk.Frame(frame)
        control_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        control_frame.columnconfigure(0, weight=1)
        
        # 格式选择
        ttk.Label(control_frame, text="导出格式:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5), pady=2)
        self.format_var = tk.StringVar(value="docx")
        format_combo = ttk.Combobox(control_frame, textvariable=self.format_var, 
                                   values=["docx", "html", "markdown"], state="readonly", width=15)
        format_combo.grid(row=0, column=1, padx=(0, 10), pady=2)
        
        # 下载按钮
        self.download_btn = ttk.Button(control_frame, text="开始下载", command=self.start_download)
        self.download_btn.grid(row=0, column=2, pady=2)
        
        # 进度条
        ttk.Label(frame, text="下载进度:").grid(row=2, column=0, sticky=tk.W, pady=(0, 5))
        self.progress = ttk.Progressbar(frame, mode='determinate')
        self.progress.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # 日志区域
        ttk.Label(frame, text="日志:").grid(row=4, column=0, sticky=tk.W, pady=(0, 5))
        self.log = scrolledtext.ScrolledText(frame, height=12)
        self.log.grid(row=5, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 5))
        
        # 配置frame行权重
        frame.rowconfigure(5, weight=1)
        
        return frame

    def browse_txt_file(self):
        """浏览并选择TXT文件"""
        file_path = filedialog.askopenfilename(
            title="选择TXT文件",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                # 清空文本框并插入文件内容
                self.url_text.delete("1.0", tk.END)
                self.url_text.insert("1.0", content)
            except Exception as e:
                messagebox.showerror("错误", f"读取文件失败: {str(e)}")

    def start_download(self):
        # 从多行文本框获取输入
        input_source = self.url_text.get("1.0", tk.END).strip()
        if not input_source:
            messagebox.showwarning("警告", "请输入链接或选择TXT文件")
            return

        format_type = self.format_var.get()
        download_path = self.path_var.get()

        self.download_btn.config(state=tk.DISABLED)
        self.progress['value'] = 0

        # 创建下载线程
        worker = DownloadWorker(self.update_ui, input_source, format_type, download_path)
        self.download_thread = threading.Thread(target=worker.run)
        self.download_thread.daemon = True
        self.download_thread.start()

    def update_ui(self, event_type, data):
        # 在主线程中更新UI
        self.root.after(0, self._update_ui, event_type, data)

    def _update_ui(self, event_type, data):
        if event_type == "progress":
            self.log.insert(tk.END, f"{data}\n")
            self.log.see(tk.END)
            self.status_var.set(data)
        elif event_type == "finished":
            self.download_btn.config(state=tk.NORMAL)
            self.progress['value'] = 100
            if isinstance(data, list):
                # 批量下载完成
                success_count = sum(1 for r in data if r.get('status') == 'success')
                status_msg = f"批量下载完成: {success_count}/{len(data)} 篇成功"
                self.status_var.set(status_msg)
            elif data and data.get('status') == 'success':
                # 单个下载完成
                output_path = data['output_path']
                status_msg = f"下载完成: {output_path}"
                self.status_var.set(status_msg)
            else:
                status_msg = "下载完成"
                self.status_var.set(status_msg)
            
            # 自动打开下载目录
            self.root.after(1000, self.open_download_directory)  # 延迟1秒后打开目录
        elif event_type == "error":
            self.download_btn.config(state=tk.NORMAL)
            self.progress['value'] = 0
            self.status_var.set(f"错误: {data}")
            self.log.insert(tk.END, f"错误: {data}\n")
            self.log.see(tk.END)
            messagebox.showerror("错误", data)


def main():
    root = tk.Tk()
    app = MainWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()