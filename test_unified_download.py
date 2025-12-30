#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试统一下载功能
"""

import unittest
from downloader.batch_downloader import BatchDownloader
import tempfile
import os


class TestUnifiedDownload(unittest.TestCase):
    def setUp(self):
        self.batch_downloader = BatchDownloader()
    
    def test_parse_single_link(self):
        """测试解析单个链接"""
        input_source = "https://mp.weixin.qq.com/s/example123"
        links = self.batch_downloader.parse_input_links(input_source)
        self.assertEqual(links, ["https://mp.weixin.qq.com/s/example123"])
    
    def test_parse_comma_separated_links(self):
        """测试解析逗号分隔的链接"""
        input_source = "https://mp.weixin.qq.com/s/link1,https://mp.weixin.qq.com/s/link2,https://mp.weixin.qq.com/s/link3"
        links = self.batch_downloader.parse_input_links(input_source)
        expected = ["https://mp.weixin.qq.com/s/link1", "https://mp.weixin.qq.com/s/link2", "https://mp.weixin.qq.com/s/link3"]
        self.assertEqual(links, expected)
    
    def test_is_valid_url(self):
        """测试URL验证功能"""
        valid_urls = [
            "https://mp.weixin.qq.com/s/article_id",
            "http://mp.weixin.qq.com/s/123456",
            "https://mp.weixin.qq.com/s?__biz=test"
        ]
        
        invalid_urls = [
            "https://example.com/article",
            "not_a_url",
            "https://mp.weixin.qq.com/profile",
            ""
        ]
        
        for url in valid_urls:
            with self.subTest(url=url):
                self.assertTrue(self.batch_downloader._is_valid_url(url))
        
        for url in invalid_urls:
            with self.subTest(url=url):
                self.assertFalse(self.batch_downloader._is_valid_url(url))
    
    def test_create_txt_file_and_parse(self):
        """测试从TXT文件解析链接"""
        # 创建临时TXT文件
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
            f.write("https://mp.weixin.qq.com/s/link1\n")
            f.write("https://mp.weixin.qq.com/s/link2\n")
            f.write("https://example.com/not_wechat\n")  # 应该被过滤掉
            f.write("https://mp.weixin.qq.com/s/link3\n")
            temp_file_path = f.name
        
        try:
            links = self.batch_downloader.parse_input_links(temp_file_path)
            expected = ["https://mp.weixin.qq.com/s/link1", "https://mp.weixin.qq.com/s/link2", "https://mp.weixin.qq.com/s/link3"]
            self.assertEqual(links, expected)
        finally:
            # 清理临时文件
            os.unlink(temp_file_path)


if __name__ == '__main__':
    unittest.main()