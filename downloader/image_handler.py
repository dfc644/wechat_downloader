import os
import requests
from urllib.parse import urljoin, urlparse
import re
from bs4 import BeautifulSoup
import base64
from io import BytesIO


class ImageHandler:
    def __init__(self, download_dir="images", use_flat_structure=False):
        self.download_dir = download_dir
        self.use_flat_structure = use_flat_structure  # 控制是否使用扁平目录结构
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'image/webp,image/apng,image/*,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.8,en-US;q=0.5,en;q=0.3',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Referer': 'https://mp.weixin.qq.com/'
        })
        
        # 确保下载目录存在
        os.makedirs(self.download_dir, exist_ok=True)
    
    def get_image_data(self, img_url):
        """
        获取图片数据而不保存到磁盘
        :param img_url: 图片链接
        :return: 图片的bytes数据和内容类型
        """
        try:
            response = self.session.get(img_url, timeout=10)
            if response.status_code == 200:
                content_type = response.headers.get('Content-Type', 'image/jpeg')
                return response.content, content_type
            else:
                print(f"获取图片失败: {img_url}, 状态码: {response.status_code}")
                return None, None
        except Exception as e:
            print(f"获取图片时出错: {img_url}, 错误: {str(e)}")
            return None, None
    
    def download_image(self, img_url, article_title):
        """
        下载单张图片
        :param img_url: 图片链接
        :param article_title: 文章标题，用于创建子目录
        :return: 本地图片路径
        """
        try:
            # 根据use_flat_structure参数决定目录结构
            if self.use_flat_structure:
                # 使用扁平结构，图片直接保存在download_dir下
                save_dir = self.download_dir
            else:
                # 为每篇文章创建子目录
                safe_title = self._sanitize_filename(article_title)
                save_dir = os.path.join(self.download_dir, safe_title)
            
            os.makedirs(save_dir, exist_ok=True)
            
            # 获取文件扩展名
            parsed_url = urlparse(img_url)
            filename = os.path.basename(parsed_url.path)
            
            # 如果没有扩展名，尝试从Content-Type获取
            if not filename or '.' not in filename:
                try:
                    response = self.session.head(img_url)
                    content_type = response.headers.get('Content-Type', '')
                except:
                    content_type = ''
                if 'jpeg' in content_type or 'jpg' in content_type:
                    filename = f"image_{hash(img_url)}.jpg"
                elif 'png' in content_type:
                    filename = f"image_{hash(img_url)}.png"
                elif 'gif' in content_type:
                    filename = f"image_{hash(img_url)}.gif"
                else:
                    filename = f"image_{hash(img_url)}.jpg"  # 默认为jpg
            
            local_path = os.path.join(save_dir, filename)
            
            # 下载图片
            response = self.session.get(img_url, stream=True)
            if response.status_code == 200:
                with open(local_path, 'wb') as f:
                    for chunk in response.iter_content(1024):
                        f.write(chunk)
                
                return local_path
            else:
                print(f"下载图片失败: {img_url}, 状态码: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"下载图片时出错: {img_url}, 错误: {str(e)}")
            return None
    
    def download_images_from_html(self, html_content, article_title):
        """
        从HTML内容中下载所有图片
        :param html_content: HTML内容
        :param article_title: 文章标题
        :return: 图片替换映射字典 {原始URL: 本地路径}
        """
        soup = BeautifulSoup(html_content, 'html.parser')
        img_tags = soup.find_all('img')
        
        img_mapping = {}
        
        for img in img_tags:
            original_src = img.get('src') or img.get('data-src') or img.get('data-original')
            if original_src:
                # 下载图片
                local_path = self.download_image(original_src, article_title)
                if local_path:
                    # 生成相对路径用于HTML中引用，避免跨驱动器问题
                    # local_path的结构为: self.download_dir/safe_title/filename
                    # 所以相对于self.download_dir的路径就是safe_title/filename
                    try:
                        rel_path = os.path.relpath(local_path, self.download_dir)
                    except ValueError:
                        # 如果跨驱动器，使用相对于当前工作目录的路径
                        try:
                            rel_path = os.path.relpath(local_path, os.getcwd())
                        except ValueError:
                            # 如果仍然跨驱动器，则使用绝对路径
                            rel_path = local_path
                    img_mapping[original_src] = rel_path
                    # 更新img标签的src属性
                    img['src'] = rel_path
                    # 移除其他图片属性以避免加载原始图片
                    if img.get('data-src'):
                        del img['data-src']
                    if img.get('data-original'):
                        del img['data-original']
        
        return str(soup), img_mapping
    
    def _sanitize_filename(self, filename):
        """
        清理文件名，移除不安全字符
        """
        # 移除或替换不安全字符
        sanitized = re.sub(r'[<>:"/\\|?*]', '_', filename)
        # 限制长度
        if len(sanitized) > 100:
            sanitized = sanitized[:100]
        return sanitized