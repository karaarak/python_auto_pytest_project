import requests
from bs4 import BeautifulSoup
import os
import time
import re
from urllib.parse import urljoin, urlparse
import sys


class AdvancedNovelDownloader:
    def __init__(self):
        self.session = requests.Session()
        # 设置更全面的请求头
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        self.debug_mode = False

    def enable_debug(self):
        """启用调试模式"""
        self.debug_mode = True

    def get_page_content(self, url):
        """获取网页内容"""
        try:
            response = self.session.get(url, timeout=15)
            # 自动检测编码
            if response.encoding == 'ISO-8859-1':
                response.encoding = response.apparent_encoding
            if response.status_code == 200:
                return response.text
            else:
                print(f"请求失败，状态码: {response.status_code}")
                return None
        except Exception as e:
            print(f"获取网页内容时出错: {e}")
            return None

    def find_content_element(self, soup):
        """智能查找小说内容元素"""
        # 扩展的选择器列表
        content_selectors = [
            '#content', '.content', '.novel-content',
            '.chapter-content', '#novel-content', '#chapter-content',
            '.text-content', '.article-content', '.read-content',
            '.chapter-text', '.chapter-body', '.article-text',
            '.book-content', '.story-content', '.novel-body',
            '.chapter-context', '.chapter-detail', '.readarea',
            '#chaptercontent', '#BookText', '#htmlContent',
            '.article-body', '.content-body', '.txt-content',
            '.novel-text', '.chapter-content-text', '.chapter-main'
        ]

        # 尝试各种选择器
        for selector in content_selectors:
            element = soup.select_one(selector)
            if element:
                if self.debug_mode:
                    print(f"使用选择器 '{selector}' 找到内容")
                return element

        # 如果选择器找不到，尝试通过文本特征查找
        # 查找包含大量文本的div
        divs = soup.find_all('div')
        text_elements = []

        for div in divs:
            # 跳过明显不是内容的元素
            if div.find_parents('header') or div.find_parents('nav') or div.find_parents('footer'):
                continue

            text = div.get_text(strip=True)
            text_length = len(text)

            # 检查是否可能是小说内容
            if text_length > 500:  # 内容较长
                # 计算中文字符比例
                chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
                chinese_ratio = chinese_chars / text_length if text_length > 0 else 0

                # 检查是否包含常见小说相关词汇
                novel_keywords = ['章', '节', '说道', '问道', '心想', '看着', '说道']
                keyword_count = sum(1 for keyword in novel_keywords if keyword in text)

                if chinese_ratio > 0.5 or keyword_count > 2:
                    text_elements.append((div, text_length, chinese_ratio, keyword_count))

        if text_elements:
            # 按长度、中文比例和关键词数量排序
            text_elements.sort(key=lambda x: (x[1], x[2], x[3]), reverse=True)
            if self.debug_mode:
                print(f"通过文本特征找到 {len(text_elements)} 个候选元素")
                for i, (elem, length, ratio, keywords) in enumerate(text_elements[:3]):
                    print(f"候选 {i + 1}: 长度={length}, 中文比例={ratio:.2f}, 关键词数={keywords}")
            return text_elements[0][0]

        return None

    def clean_content(self, text):
        """清理和格式化内容"""
        if not text:
            return "无法提取内容"

        # 移除多余的空白字符
        text = re.sub(r'\s+', ' ', text)

        # 移除常见的广告文本
        ad_patterns = [
            r'请收藏.*?访问', r'天才一秒记住本站地址', r'手机用户请浏览',
            r'PS:.*?求.*?推荐', r'请记住本书首发域名', r'笔趣阁.*?最快更新',
            r'【.*?】', r'（.*?PS：.*?）', r'<!--.*?-->', r'&nbsp;'
        ]

        for pattern in ad_patterns:
            text = re.sub(pattern, '', text)

        # 格式化段落
        text = re.sub(r'([。！？；])\s*', r'\1\n\n', text)

        # 处理对话
        text = re.sub(r'([\"\"''""])([^""'']+?)([""''""])', r'\1\2\3\n', text)

        return text.strip()

    def extract_novel_content(self, html, url=None):
        """提取小说内容"""
        soup = BeautifulSoup(html, 'html.parser')

        # 移除脚本和样式标签
        for script in soup(["script", "style"]):
            script.decompose()

        content_element = self.find_content_element(soup)

        if not content_element:
            if self.debug_mode:
                # 调试信息：显示页面结构
                print("页面结构分析:")
                for tag in soup.find_all(limit=20):
                    if tag.name in ['div', 'article', 'section']:
                        classes = ' '.join(tag.get('class', [])) if tag.get('class') else ''
                        id_attr = tag.get('id', '')
                        print(f"<{tag.name} class='{classes}' id='{id_attr}'>")

            return "无法找到小说内容"

        # 提取文本
        text = content_element.get_text()

        # 清理内容
        cleaned_text = self.clean_content(text)

        return cleaned_text

    def extract_chapter_links(self, html, base_url):
        """提取章节链接"""
        soup = BeautifulSoup(html, 'html.parser')

        # 扩展的章节链接选择器
        chapter_selectors = [
            'a[href*="chapter"]',
            'a[href*="read"]',
            'a[href*="book"]',
            'a[href*="txt"]',
            'a[href*="article"]',
            '.chapter-list a',
            '.directory a',
            '.list-chapter a',
            '.chapter-item a',
            '.book-list a',
            '.article-list a',
            '.volume-list a',
            '#chapter-list a',
            '#directory a',
            '.catalog a'
        ]

        chapter_links = []

        for selector in chapter_selectors:
            links = soup.select(selector)
            for link in links:
                href = link.get('href')
                if href:
                    full_url = urljoin(base_url, href)
                    title = link.get_text().strip()

                    # 过滤明显不是章节的链接
                    if len(title) > 100 or len(title) < 2:
                        continue

                    # 检查是否包含章节相关关键词
                    chapter_keywords = ['章', '节', '卷', '第', '回']
                    if any(keyword in title for keyword in chapter_keywords) or re.search(r'\d+', title):
                        chapter_links.append((title, full_url))

        # 去重
        seen = set()
        unique_links = []
        for title, url in chapter_links:
            if url not in seen:
                seen.add(url)
                unique_links.append((title, url))

        # 按URL中的数字排序（如果可能）
        try:
            unique_links.sort(key=lambda x: [
                int(s) if s.isdigit() else s.lower()
                for s in re.split(r'(\d+)', x[1])
            ])
        except:
            # 如果排序失败，保持原顺序
            pass

        if self.debug_mode:
            print(f"找到 {len(unique_links)} 个章节链接")
            for i, (title, url) in enumerate(unique_links[:5]):
                print(f"  {i + 1}. {title} -> {url}")

        return unique_links

    def download_novel(self, start_url, output_file="novel.txt", max_chapters=None):
        """下载小说"""
        print(f"开始下载小说，起始URL: {start_url}")

        # 获取起始页面
        html = self.get_page_content(start_url)
        if not html:
            print("无法获取起始页面")
            return False

        # 尝试提取章节链接
        chapter_links = self.extract_chapter_links(html, start_url)

        # 如果没有找到章节链接，尝试直接下载当前页面
        if not chapter_links:
            print("未找到章节链接，尝试直接下载当前页面内容")
            content = self.extract_novel_content(html, start_url)

            if content == "无法找到小说内容":
                print("无法提取内容，尝试备用方法...")
                # 备用方法：直接提取所有文本
                soup = BeautifulSoup(html, 'html.parser')
                text = soup.get_text()
                content = self.clean_content(text)

            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"小说已保存到: {output_file}")
            return True

        print(f"找到 {len(chapter_links)} 个章节")

        # 限制章节数量
        if max_chapters and len(chapter_links) > max_chapters:
            chapter_links = chapter_links[:max_chapters]
            print(f"将下载前 {max_chapters} 个章节")

        # 下载每个章节
        successful_chapters = 0
        with open(output_file, 'w', encoding='utf-8') as f:
            for i, (title, url) in enumerate(chapter_links, 1):
                print(f"下载第 {i}/{len(chapter_links)} 章: {title}")

                # 获取章节内容
                chapter_html = self.get_page_content(url)
                if chapter_html:
                    content = self.extract_novel_content(chapter_html, url)

                    # 写入文件
                    f.write(f"第{i}章 {title}\n\n")
                    f.write(content)
                    f.write("\n\n" + "=" * 50 + "\n\n")

                    if content != "无法找到小说内容":
                        successful_chapters += 1
                    else:
                        print(f"  警告: 第{i}章内容提取失败")
                else:
                    f.write(f"第{i}章 {title} - 下载失败\n\n")
                    print(f"  错误: 第{i}章下载失败")

                # 添加延迟，避免请求过快
                time.sleep(0.5)

        print(f"小说下载完成，成功下载 {successful_chapters}/{len(chapter_links)} 章")
        print(f"保存到: {output_file}")
        return successful_chapters > 0


def main():
    """主函数"""
    downloader = AdvancedNovelDownloader()

    print("高级网页小说下载器")
    print("=" * 40)

    # 获取用户输入
    url = input("请输入小说目录页或章节页的URL: ").strip()
    if not url:
        print("URL不能为空")
        return

    # 询问是否启用调试模式
    debug = input("是否启用调试模式? (y/N): ").strip().lower()
    if debug == 'y':
        downloader.enable_debug()

    output_file = input("请输入输出文件名(默认: novel.txt): ").strip()
    if not output_file:
        output_file = "novel.txt"

    max_chapters_input = input("请输入最大下载章节数(留空则下载所有章节): ").strip()
    max_chapters = int(max_chapters_input) if max_chapters_input else None

    # 开始下载
    try:
        downloader.download_novel(url, output_file, max_chapters)
    except KeyboardInterrupt:
        print("\n用户中断下载")
    except Exception as e:
        print(f"下载过程中出现错误: {e}")


if __name__ == "__main__":
    main()