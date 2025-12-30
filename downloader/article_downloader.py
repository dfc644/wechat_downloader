import requests
from bs4 import BeautifulSoup
import os
import re
from urllib.parse import urljoin, urlparse
import time
from utils.helpers import project_root


class ArticleDownloader:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.8,en-US;q=0.5,en;q=0.3',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        })
    
    def download_article(self, url):
        """
        下载单篇微信文章
        :param url: 文章链接
        :return: 文章内容字典
        """
        try:
            response = self.session.get(url)
            response.encoding = 'utf-8'
            
            if response.status_code != 200:
                raise Exception(f"无法访问文章页面，状态码: {response.status_code}")
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 提取文章标题
            title_tag = soup.find('h1', {'class': 'rich_media_title'})
            if not title_tag:
                title_tag = soup.find('h1')
            title = title_tag.get_text().strip() if title_tag else "未获取到标题"
            
            # 提取作者
            author_tag = soup.find('a', {'class': 'profile_nickname'})
            if not author_tag:
                author_tag = soup.find('span', {'class': 'rich_media_meta rich_media_meta_text'})
            author = author_tag.get_text().strip() if author_tag else "未知作者"
            
            # 提取发布时间
            publish_time = ""
            time_tag = soup.find('em', {'id': 'publish_time'})
            if time_tag:
                publish_time = time_tag.get_text().strip()
            
            # 提取正文内容
            content_div = soup.find('div', {'id': 'js_content'})
            if not content_div:
                content_div = soup.find('div', {'class': re.compile(r'.*rich_media_content.*')})
            
            if not content_div:
                raise Exception("未能找到文章内容")
            
            content_html = str(content_div)
            
            return {
                'title': title,
                'author': author,
                'publish_time': publish_time,
                'content_html': content_html,
                'original_url': url
            }
            
        except Exception as e:
            raise Exception(f"下载文章失败: {str(e)}")
    
    def extract_images(self, html_content):
        """
        从HTML内容中提取所有图片链接
        :param html_content: HTML内容
        :return: 图片链接列表
        """
        soup = BeautifulSoup(html_content, 'html.parser')
        img_tags = soup.find_all('img')
        img_urls = []
        
        for img in img_tags:
            src = img.get('src') or img.get('data-src') or img.get('data-original')
            if src:
                img_urls.append(src)
        
        return img_urls