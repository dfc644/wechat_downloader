import os
import markdownify
from bs4 import BeautifulSoup
from docx import Document
from docx.shared import Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
import requests
from io import BytesIO
from PIL import Image as PILImage

class FormatConverter:
    def __init__(self):
        pass
    
    def html_to_docx(self, html_content, output_path, title="微信文章", base_path=None):
        """
        将HTML转换为DOCX
        :param html_content: HTML内容
        :param output_path: 输出DOCX路径
        :param title: 文档标题
        :param base_path: 图片本地路径
        """
        try:
            # 确保输出目录存在
            output_dir = os.path.dirname(output_path)
            if output_dir and not os.path.exists(output_dir):
                os.makedirs(output_dir, exist_ok=True)
            
            doc = Document()
            
            # 设置标题
            title_para = doc.add_heading(title, 0)
            title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            
            # 解析HTML内容
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # 处理所有元素，而不仅仅是直接子元素
            self._process_element(doc, soup, base_path)
            
            doc.save(output_path)
        except Exception as e:
            raise Exception(f"DOCX转换失败: {str(e)}")
    
    def _add_text_to_paragraph(self, paragraph, element):
        """向段落添加文本内容"""
        if isinstance(element, str):
            paragraph.add_run(element)
        else:
            for content in element.contents:
                if isinstance(content, str):
                    paragraph.add_run(content)
                elif content.name == 'strong' or content.name == 'b':
                    run = paragraph.add_run(content.get_text())
                    run.bold = True
                elif content.name == 'em' or content.name == 'i':
                    run = paragraph.add_run(content.get_text())
                    run.italic = True
                elif content.name == 'a':
                    run = paragraph.add_run(content.get_text())
                    # 简单处理链接，实际可以添加超链接
                    run.underline = True
                else:
                    paragraph.add_run(content.get_text())
    
    def _add_image_to_document(self, doc, img_element, base_path):
        """向文档添加图片"""
        try:
            img_src = img_element.get('src', '')
            if img_src:
                img_path = None
                # 如果是本地图片路径
                if base_path and os.path.isabs(img_src):
                    # 如果img_src已经是绝对路径，直接使用
                    img_path = img_src
                elif base_path:
                    # 尝试构造本地图片路径，使用base_path作为根目录
                    # img_src可能是相对路径，如"文章标题/图片文件名.jpg"
                    local_img_path = os.path.join(base_path, img_src)
                    if os.path.exists(local_img_path):
                        img_path = local_img_path
                    else:
                        # 尝试只使用文件名部分
                        filename = os.path.basename(img_src)
                        if filename:  # 确保filename不为空
                            local_img_path = os.path.join(base_path, filename)
                            if os.path.exists(local_img_path):
                                img_path = local_img_path
                
                if img_path and os.path.exists(img_path):
                    # 添加本地图片
                    paragraph = doc.add_paragraph()
                    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    run = paragraph.add_run()
                    run.add_picture(img_path, width=Inches(5))
                else:
                    # 尝试从网络下载图片
                    try:
                        response = requests.get(img_src)
                        if response.status_code == 200:
                            image_stream = BytesIO(response.content)
                            # 检查图片格式
                            try:
                                pil_img = PILImage.open(image_stream)
                                image_stream.seek(0)  # 重置流位置
                                
                                paragraph = doc.add_paragraph()
                                paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                                run = paragraph.add_run()
                                run.add_picture(image_stream, width=Inches(5))
                            except Exception:
                                # 如果无法处理图片格式，跳过
                                pass
                    except Exception:
                        # 如果无法下载图片，跳过
                        pass
        except Exception as e:
            # 如果添加图片失败，继续处理
            print(f"添加图片失败: {img_src}, 错误: {str(e)}")
            pass
    
    def _process_element(self, doc, element, base_path):
        """处理HTML元素及其子元素"""
        if hasattr(element, 'contents'):
            for content in element.contents:
                if hasattr(content, 'name'):  # 这是一个标签
                    if content.name == 'p':
                        para = doc.add_paragraph()
                        self._add_text_to_paragraph(para, content)
                    elif content.name == 'img':
                        self._add_image_to_document(doc, content, base_path)
                    elif content.name in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
                        level = int(content.name[1])
                        doc.add_heading(content.get_text().strip(), level=level)
                    elif content.name in ['div', 'section', 'article', 'main', 'body']:
                        # 递归处理容器元素
                        self._process_element(doc, content, base_path)
                    else:
                        # 处理其他标签
                        self._process_element(doc, content, base_path)
                else:  # 这是文本节点
                    # 处理纯文本内容
                    text = str(content).strip()
                    if text:
                        # 如果当前文档中没有段落，创建一个
                        if not doc.paragraphs:
                            para = doc.add_paragraph()
                        else:
                            # 使用最后一个段落
                            para = doc.paragraphs[-1]
                        para.add_run(text)
    
    def _process_container_element(self, doc, element, base_path):
        """处理容器元素"""
        for content in element.children:
            if content.name == 'p':
                para = doc.add_paragraph()
                self._add_text_to_paragraph(para, content)
            elif content.name == 'img':
                self._add_image_to_document(doc, content, base_path)
            elif content.name in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
                level = int(content.name[1])
                doc.add_heading(content.get_text().strip(), level=level)
            elif content.name in ['div', 'section', 'article', 'main']:
                # 递归处理嵌套容器元素
                self._process_element(doc, content, base_path)
            elif content.name is None and str(content).strip():
                # 纯文本内容
                para = doc.add_paragraph()
                para.add_run(str(content).strip())
    
    def html_to_markdown(self, html_content):
        """
        将HTML转换为Markdown
        :param html_content: HTML内容
        :return: Markdown内容
        """
        try:
            # 解析HTML内容以处理图片路径
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # 确保所有图片路径都正确转换为markdown格式
            for img in soup.find_all('img'):
                src = img.get('src')
                if src:
                    # 如果是本地路径，确保它能正确转换为markdown图片语法
                    alt_text = img.get('alt', '')
                    # markdownify should handle this correctly, but let's ensure proper formatting
                    # by making sure the img tag is properly formatted
            
            # 使用markdownify转换HTML到Markdown
            md_content = markdownify.markdownify(str(soup), heading_style="ATX")
            return md_content
        except Exception as e:
            raise Exception(f"Markdown转换失败: {str(e)}")
    
    def save_as_html(self, html_content, output_path, title="微信文章", author="未知", publish_time="未知"):
        """
        保存为HTML文件
        :param html_content: HTML内容
        :param output_path: 输出路径
        :param title: 文档标题
        :param author: 作者
        :param publish_time: 发布时间
        """
        try:
            # 确保输出目录存在
            output_dir = os.path.dirname(output_path)
            if output_dir and not os.path.exists(output_dir):
                os.makedirs(output_dir, exist_ok=True)
            
            styled_html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="utf-8">
                <title>{title}</title>
                <style>
                    body {{
                        font-family: "Microsoft YaHei", Arial, sans-serif;
                        line-height: 1.6;
                        margin: 40px;
                        max-width: 800px;
                        margin: 0 auto;
                        padding: 20px;
                        color: #333;
                    }}
                    img {{
                        max-width: 100%;
                        height: auto;
                    }}
                    p {{
                        margin: 1em 0;
                    }}
                    .article-header {{
                        border-bottom: 1px solid #eee;
                        padding-bottom: 10px;
                        margin-bottom: 20px;
                    }}
                </style>
            </head>
            <body>
                <div class="article-header">
                    <h1>{title}</h1>
                    <p><strong>作者:</strong> {author}</p>
                    <p><strong>发布时间:</strong> {publish_time}</p>
                </div>
                {html_content}
            </body>
            </html>
            """
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(styled_html)
                
        except Exception as e:
            raise Exception(f"HTML保存失败: {str(e)}")