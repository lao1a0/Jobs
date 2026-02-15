#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDF处理器模块
负责从PDF文件中提取文本内容
"""

import os
import pdfplumber
from typing import Optional, List
import logging
from pathlib import Path

# 设置日志
logger = logging.getLogger(__name__)


class PDFProcessor:
    """PDF处理器类"""
    
    def __init__(self):
        self.supported_formats = ['.pdf']
        
    def extract_text(self, pdf_path: str) -> str:
        """
        从PDF文件中提取文本内容
        
        Args:
            pdf_path: PDF文件路径
            
        Returns:
            提取的文本内容
            
        Raises:
            FileNotFoundError: 文件不存在
            ValueError: 文件格式不支持
            Exception: 其他处理错误
        """
        pdf_path_obj = Path(pdf_path)
        
        if not pdf_path_obj.exists():
            raise FileNotFoundError(f"文件不存在: {pdf_path_obj}")
        
        # 检查文件格式
        if pdf_path_obj.suffix.lower() not in self.supported_formats:
            raise ValueError(f"不支持的文件格式: {pdf_path_obj.suffix}")
        
        try:
            text_content = ""
            
            # 使用pdfplumber提取文本
            with pdfplumber.open(pdf_path) as pdf:
                total_pages = len(pdf.pages)
                logger.info(f"正在处理PDF文件，共{total_pages}页")
                
                for page_num, page in enumerate(pdf.pages, 1):
                    page_text = page.extract_text()
                    if page_text:
                        text_content += page_text + "\n"
                    logger.debug(f"已处理第{page_num}页")
            
            # 清理文本
            cleaned_text = self._clean_text(text_content)
            
            logger.info(f"成功提取文本，共{len(cleaned_text)}个字符")
            return cleaned_text
            
        except Exception as e:
            logger.error(f"PDF处理失败: {str(e)}")
            raise Exception(f"PDF处理失败: {str(e)}")
    
    def _clean_text(self, text: str) -> str:
        """
        清理提取的文本
        
        Args:
            text: 原始文本
            
        Returns:
            清理后的文本
        """
        # 移除多余的空白字符
        lines = text.split('\n')
        cleaned_lines = []
        
        for line in lines:
            line = line.strip()
            if line:  # 只保留非空行
                cleaned_lines.append(line)
        
        # 重新组合文本
        cleaned_text = '\n'.join(cleaned_lines)
        
        # 移除特殊字符和多余的空格
        import re
        cleaned_text = re.sub(r'\s+', ' ', cleaned_text)
        cleaned_text = re.sub(r'[^\w\s\-\.,;:@#()+\u4e00-\u9fff]', '', cleaned_text)
        
        return cleaned_text.strip()
    
    def extract_text_with_layout(self, pdf_path: str) -> List[dict]:
        """
        提取带布局信息的文本
        
        Args:
            pdf_path: PDF文件路径
            
        Returns:
            包含布局信息的文本列表
        """
        pdf_path_obj = Path(pdf_path)
        
        if not pdf_path_obj.exists():
            raise FileNotFoundError(f"文件不存在: {pdf_path_obj}")
        
        try:
            layout_info = []
            
            with pdfplumber.open(pdf_path) as pdf:
                for page_num, page in enumerate(pdf.pages, 1):
                    # 提取页面文本和布局信息
                    page_data = {
                        'page_number': page_num,
                        'text': page.extract_text(),
                        'chars': page.chars,
                        'lines': page.extract_text_lines(),
                        'words': page.extract_words()
                    }
                    layout_info.append(page_data)
            
            return layout_info
            
        except Exception as e:
            logger.error(f"布局提取失败: {str(e)}")
            raise Exception(f"布局提取失败: {str(e)}")
    
    def validate_pdf(self, pdf_path: str) -> bool:
        """
        验证PDF文件是否有效
        
        Args:
            pdf_path: PDF文件路径
            
        Returns:
            是否有效
        """
        try:
            pdf_path_obj = Path(pdf_path)
            if not pdf_path_obj.exists():
                return False
            
            with pdfplumber.open(pdf_path_obj) as pdf:
                # 尝试读取第一页
                if len(pdf.pages) > 0:
                    first_page = pdf.pages[0]
                    text = first_page.extract_text()
                    return text is not None and len(text.strip()) > 0
            return False
            
        except Exception as e:
            logger.error(f"PDF验证失败: {str(e)}")
            return False
    
    def get_pdf_info(self, pdf_path: str) -> dict:
        """
        获取PDF文件信息
        
        Args:
            pdf_path: PDF文件路径
            
        Returns:
            PDF信息字典
        """
        try:
            pdf_path_obj = Path(pdf_path)
            
            if not pdf_path_obj.exists():
                raise FileNotFoundError(f"文件不存在: {pdf_path_obj}")
            
            with pdfplumber.open(pdf_path_obj) as pdf:
                info = {
                    'pages': len(pdf.pages),
                    'file_size': pdf_path_obj.stat().st_size,
                    'file_name': pdf_path_obj.name,
                    'file_path': str(pdf_path_obj),
                    'is_valid': self.validate_pdf(str(pdf_path_obj))
                }
                
                # 尝试获取元数据
                if pdf.metadata:
                    info['metadata'] = dict(pdf.metadata)
                
                return info
                
        except Exception as e:
            logger.error(f"获取PDF信息失败: {str(e)}")
            return {
                'pages': 0,
                'file_size': 0,
                'file_name': pdf_path_obj.name if pdf_path_obj.exists() else '',
                'file_path': str(pdf_path_obj),
                'is_valid': False,
                'error': str(e)
            }


# 全局PDF处理器实例
pdf_processor = PDFProcessor()
