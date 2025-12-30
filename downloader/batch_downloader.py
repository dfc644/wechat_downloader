import requests
from bs4 import BeautifulSoup
import re
import os
from urllib.parse import urljoin, urlparse
from .article_downloader import ArticleDownloader
from .image_handler import ImageHandler
from .format_converter import FormatConverter


class BatchDownloader:
    def __init__(self):
        self.article_downloader = ArticleDownloader()
        self.format_converter = FormatConverter()
    
    def set_image_handler(self, image_download_dir="images"):
        """设置图片处理器"""
        self.image_handler = ImageHandler(download_dir=image_download_dir)
    
    def parse_input_links(self, input_source):
        """
        解析输入源，支持多种格式：
        1. TXT文件路径
        2. 逗号分隔的链接字符串
        3. 每行一个链接的多行文本
        4. 单个链接
        5. 历史消息链接（保持原有功能）
        
        :param input_source: 输入源
        :return: 链接列表
        """
        links = []
        
        # 检查是否为文件路径（以.txt结尾且文件存在）
        if input_source.lower().endswith('.txt') and os.path.isfile(input_source):
            # 读取TXT文件
            with open(input_source, 'r', encoding='utf-8') as f:
                content = f.read().strip()
                links = self._extract_links_from_text(content)
        elif '\n' in input_source or '\r' in input_source:
            # 多行输入，每行可能包含一个或多个链接
            lines = input_source.splitlines()
            for line in lines:
                line = line.strip()
                if line:
                    if ',' in line:
                        # 行内有逗号分隔的链接
                        raw_links = [link.strip() for link in line.split(',')]
                        links.extend([link for link in raw_links if self._is_valid_url(link)])
                    elif self._is_valid_url(line):
                        # 单个链接
                        links.append(line)
        elif ',' in input_source:
            # 逗号分隔的链接
            raw_links = [link.strip() for link in input_source.split(',')]
            links = [link for link in raw_links if self._is_valid_url(link)]
        elif self._is_valid_url(input_source):
            # 单个链接或历史消息链接
            if 'mp.weixin.qq.com/profile' in input_source or 'mp.weixin.qq.com/mp/homepage' in input_source:
                # 如果是历史消息页面，提取其中的文章链接
                links = self.extract_article_links(input_source)
            else:
                # 单个文章链接
                links = [input_source]
        
        return links

    def _extract_links_from_text(self, text):
        """从文本中提取链接"""
        # 使用正则表达式查找链接
        url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
        urls = re.findall(url_pattern, text)
        # 过滤出有效的微信文章链接
        valid_urls = [url for url in urls if self._is_valid_url(url)]
        return valid_urls

    def _is_valid_url(self, url):
        """检查URL是否为有效的微信文章链接"""
        try:
            parsed = urlparse(url)
            # 检查是否为微信域名且包含文章路径
            return bool(parsed.netloc and parsed.path and 
                       ('mp.weixin.qq.com' in parsed.netloc) and 
                       ('/s/' in parsed.path or '/s?' in url))
        except:
            return False

    def extract_article_links(self, history_url):
        """
        从历史消息页面提取文章链接
        注意：由于微信的反爬机制，这可能需要更复杂的方法
        :param history_url: 历史消息页面链接
        :return: 文章链接列表
        """
        try:
            # 这里只是一个示例实现，实际可能需要更复杂的方法
            # 因为微信对历史消息页面有反爬措施
            session = self.article_downloader.session
            response = session.get(history_url)
            response.encoding = 'utf-8'
            
            if response.status_code != 200:
                raise Exception(f"无法访问历史消息页面，状态码: {response.status_code}")
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 查找文章链接（这可能需要根据实际页面结构调整）
            links = []
            # 尝试多种可能的选择器
            for link_selector in [
                'a[href*="mp.weixin.qq.com/s"]',
                '.weui_media_box a',
                '.txt_info a',
                'a[href^="http://mp.weixin.qq.com/s"]',
                'a[href^="https://mp.weixin.qq.com/s"]'
            ]:
                found_links = soup.select(link_selector)
                for link in found_links:
                    href = link.get('href')
                    if href and ('mp.weixin.qq.com/s' in href):
                        full_url = urljoin(history_url, href)
                        if full_url not in links:
                            links.append(full_url)
            
            return links
            
        except Exception as e:
            print(f"提取文章链接失败: {str(e)}")
            # 返回示例链接用于测试
            return []
    
    def batch_download(self, urls, output_dir="output", format_type="pdf", image_download_dir=None, callback=None):
        """
        批量下载文章
        :param urls: 文章链接列表
        :param output_dir: 输出目录
        :param format_type: 输出格式 ('pdf', 'html', 'markdown')
        :param image_download_dir: 图片下载目录
        :param callback: 回调函数，用于更新进度信息
        :return: 下载结果列表
        """
        import os
        results = []
        
        # 创建输出目录
        os.makedirs(output_dir, exist_ok=True)
        
        # 设置图片处理器
        # 对于markdown格式，使用与输出文件相同的目录存储图片，并使用扁平结构
        if format_type.lower() == 'markdown' and not image_download_dir:
            image_download_dir = output_dir
            # 对于markdown格式，使用扁平目录结构
            self.image_handler = ImageHandler(download_dir=image_download_dir, use_flat_structure=True)
        elif format_type.lower() == 'docx' and not image_download_dir:
            # 对于docx格式，如果没有指定图片目录，则使用专门的图片目录
            image_download_dir = os.path.join(output_dir, "batch_images")
            self.set_image_handler(image_download_dir)
        else:
            if image_download_dir:
                self.set_image_handler(image_download_dir)
            else:
                self.set_image_handler()  # 使用默认目录
        
        total = len(urls)
        for i, url in enumerate(urls, 1):
            try:
                progress_msg = f"正在下载第 {i}/{total} 篇文章: {url}"
                if callback:
                    callback("progress", progress_msg)
                else:
                    print(progress_msg)
                
                # 下载文章
                article_data = self.article_downloader.download_article(url)
                
                # 处理图片
                processed_html, img_mapping = self.image_handler.download_images_from_html(
                    article_data['content_html'], 
                    article_data['title']
                )
                
                # 根据指定格式保存
                safe_title = self._sanitize_filename(article_data['title'])
                output_path = os.path.join(output_dir, f"{safe_title}.{format_type}")
                
                if format_type.lower() == 'pdf':
                    self.format_converter.html_to_pdf(
                        processed_html, 
                        output_path, 
                        article_data['title']
                    )
                elif format_type.lower() == 'html':
                    self.format_converter.save_as_html(
                        processed_html, 
                        output_path, 
                        article_data['title'],
                        article_data.get('author', '未知'),
                        article_data.get('publish_time', '未知')
                    )
                elif format_type.lower() == 'markdown':
                    md_content = self.format_converter.html_to_markdown(processed_html)
                    output_path = os.path.join(output_dir, f"{safe_title}.md")
                    with open(output_path, 'w', encoding='utf-8') as f:
                        f.write(f"# {article_data['title']}\n\n")
                        f.write(f"作者: {article_data['author']}\n\n")
                        f.write(f"发布时间: {article_data['publish_time']}\n\n")
                        f.write(md_content)
                
                results.append({
                    'url': url,
                    'title': article_data['title'],
                    'status': 'success',
                    'output_path': output_path
                })
                
                completed_msg = f"完成: {article_data['title']}"
                if callback:
                    callback("progress", completed_msg)
                else:
                    print(completed_msg)
                
            except Exception as e:
                error_msg = f"下载失败 {url}: {str(e)}"
                if callback:
                    callback("progress", error_msg)
                else:
                    print(error_msg)
                    
                results.append({
                    'url': url,
                    'title': '未知标题',
                    'status': 'failed',
                    'error': str(e)
                })
        
        return results
    
    def _sanitize_filename(self, filename):
        """
        清理文件名，移除不安全字符
        """
        import re
        # 移除或替换不安全字符
        sanitized = re.sub(r'[<>:"/\\|?*]', '_', filename)
        # 限制长度
        if len(sanitized) > 100:
            sanitized = sanitized[:100]
        return sanitized