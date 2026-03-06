# -*- coding: utf-8 -*-
"""
文件分析服务（增强版）
支持：文本文档、代码文件、Excel、PDF、Word 等
"""
import os
import chardet
from pathlib import Path
from typing import Dict, List, Optional, Any
from loguru import logger


class FileAnalyzer:
    """
    文件分析器类（增强版）
    
    支持的文件类型：
    - 文本文档：.txt, .md
    - 代码文件：.py, .js, .ts, .jsx, .tsx, .java, .cpp, .c, .h
    - 标记文件：.html, .css, .json, .yaml, .yml, .xml
    - 数据文件：.csv
    - Office 文档：.xlsx, .xls, .docx, .pdf
    """
    
    def __init__(self):
        # 文本类文件（可直接读取）
        self.text_extensions = {
            '.txt', '.md', '.py', '.js', '.ts', '.jsx', '.tsx',
            '.json', '.yaml', '.yml', '.csv', '.html', '.css',
            '.java', '.cpp', '.c', '.h', '.xml'
        }
        
        # Office 和 PDF 文件（需要特殊处理）
        self.office_extensions = {'.xlsx', '.xls', '.docx', '.pdf'}
        
        # 所有支持的扩展名
        self.supported_extensions = self.text_extensions | self.office_extensions
        
        logger.info("文件分析器初始化完成（增强版）")
    
    def analyze_file(self, file_path: str) -> Dict[str, Any]:
        """
        分析单个文件
        
        Args:
            file_path: 文件路径
            
        Returns:
            包含分析结果的字典
        """
        path = Path(file_path)
        
        if not path.exists():
            logger.error(f"文件不存在：{file_path}")
            return {"error": "文件不存在"}
        
        # 获取基础信息
        result = {
            "filename": path.name,
            "extension": path.suffix.lower(),
            "size_bytes": path.stat().st_size,
            "size_human": self._format_size(path.stat().st_size),
            "path": str(path),
        }
        
        # 检查是否支持的文件类型
        if path.suffix.lower() not in self.supported_extensions:
            result["supported"] = False
            result["message"] = f"不支持的文件类型：{path.suffix}"
            logger.warning(f"不支持的文件类型：{path.suffix}")
            return result
        
        result["supported"] = True
        
        # 根据文件类型选择分析方法
        try:
            if path.suffix.lower() in self.office_extensions:
                # Office/PDF 文件
                content_result = self._read_office_file(path)
            else:
                # 文本类文件
                content_result = self._read_text_file(path)
            
            result.update(content_result)
            logger.info(f"文件分析成功：{path.name}")
            
        except Exception as e:
            logger.error(f"文件读取失败：{path.name}, 错误：{str(e)}")
            result["error"] = str(e)
        
        return result
    
    def _read_text_file(self, path: Path) -> Dict[str, Any]:
        """
        读取文本类文件
        
        Args:
            path: 文件路径
            
        Returns:
            文件内容和分析结果
        """
        # 读取原始字节
        with open(path, 'rb') as f:
            raw_data = f.read()
        
        # 检测编码
        detected = chardet.detect(raw_data)
        encoding = detected['encoding'] or 'utf-8'
        
        # 解码内容
        try:
            content = raw_data.decode(encoding)
        except UnicodeDecodeError:
            content = raw_data.decode('utf-8', errors='ignore')
        
        result = {
            "content": content,
            "line_count": len(content.splitlines()),
            "char_count": len(content),
            "word_count": len(content.split()),
        }
        
        # 代码文件额外分析
        if path.suffix.lower() in {'.py', '.js', '.ts', '.java', '.cpp'}:
            result["code_stats"] = self._analyze_code(content, path.suffix)
        
        return result
    
    def _read_office_file(self, path: Path) -> Dict[str, Any]:
        """
        读取 Office/PDF 文件
        
        Args:
            path: 文件路径
            
        Returns:
            提取的文本内容和分析结果
        """
        ext = path.suffix.lower()
        content = ""
        metadata = {}
        
        if ext == '.pdf':
            content, metadata = self._read_pdf(path)
        elif ext in {'.xlsx', '.xls'}:
            content, metadata = self._read_excel(path)
        elif ext == '.docx':
            content, metadata = self._read_word(path)
        
        result = {
            "content": content,
            "metadata": metadata,
        }
        
        if content:
            result["line_count"] = len(content.splitlines())
            result["char_count"] = len(content)
            result["word_count"] = len(content.split())
        
        return result
    
    def _read_pdf(self, path: Path) -> tuple:
        """
        读取 PDF 文件
        
        Returns:
            (文本内容，元数据)
        """
        try:
            from pypdf import PdfReader
            
            reader = PdfReader(str(path))
            text_parts = []
            
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    text_parts.append(text)
            
            metadata = {
                "page_count": len(reader.pages),
                "file_type": "PDF",
            }
            
            return "\n\n".join(text_parts), metadata
            
        except ImportError:
            return "[需要安装 pypdf: pip install pypdf]", {"error": "缺少依赖"}
        except Exception as e:
            return f"[PDF 读取失败：{str(e)}]", {"error": str(e)}
    
    def _read_excel(self, path: Path) -> tuple:
        """
        读取 Excel 文件
        
        Returns:
            (文本内容，元数据)
        """
        try:
            ext = path.suffix.lower()
            
            if ext == '.xlsx':
                from openpyxl import load_workbook
                wb = load_workbook(filename=str(path), read_only=True)
            else:  # .xls
                import xlrd
                wb = xlrd.open_workbook(str(path))
            
            sheets_data = []
            metadata = {
                "sheet_count": len(wb.sheetnames) if hasattr(wb, 'sheetnames') else len(wb.sheet_names()),
                "file_type": "Excel",
            }
            
            # 读取每个工作表
            if hasattr(wb, 'sheetnames'):  # openpyxl
                for sheet_name in wb.sheetnames:
                    sheet = wb[sheet_name]
                    sheet_data = self._extract_sheet_data_openpyxl(sheet)
                    sheets_data.append(f"=== {sheet_name} ===\n{sheet_data}")
            else:  # xlrd
                for sheet_name in wb.sheet_names():
                    sheet = wb.sheet_by_name(sheet_name)
                    sheet_data = self._extract_sheet_data_xlrd(sheet)
                    sheets_data.append(f"=== {sheet_name} ===\n{sheet_data}")
            
            return "\n\n".join(sheets_data), metadata
            
        except ImportError as e:
            return f"[需要安装 Excel 库：pip install openpyxl xlrd]", {"error": "缺少依赖"}
        except Exception as e:
            return f"[Excel 读取失败：{str(e)}]", {"error": str(e)}
    
    def _extract_sheet_data_openpyxl(self, sheet) -> str:
        """提取 openpyxl 工作表数据"""
        rows = []
        for row in sheet.iter_rows(values_only=True):
            if any(cell is not None for cell in row):
                row_data = [str(cell) if cell is not None else '' for cell in row]
                rows.append('\t'.join(row_data))
        return '\n'.join(rows)
    
    def _extract_sheet_data_xlrd(self, sheet) -> str:
        """提取 xlrd 工作表数据"""
        rows = []
        for row_idx in range(sheet.nrows):
            row = sheet.row_values(row_idx)
            if any(cell for cell in row):
                rows.append('\t'.join(str(cell) for cell in row))
        return '\n'.join(rows)
    
    def _read_word(self, path: Path) -> tuple:
        """
        读取 Word 文件
        
        Returns:
            (文本内容，元数据)
        """
        try:
            from docx import Document
            
            doc = Document(str(path))
            paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]
            
            metadata = {
                "paragraph_count": len(paragraphs),
                "file_type": "Word",
            }
            
            return "\n\n".join(paragraphs), metadata
            
        except ImportError:
            return "[需要安装 python-docx: pip install python-docx]", {"error": "缺少依赖"}
        except Exception as e:
            return f"[Word 读取失败：{str(e)}]", {"error": str(e)}
    
    def _analyze_code(self, content: str, extension: str) -> Dict[str, Any]:
        """分析代码文件统计信息"""
        lines = content.splitlines()
        
        stats = {
            "total_lines": len(lines),
            "blank_lines": sum(1 for line in lines if not line.strip()),
            "comment_lines": 0,
            "code_lines": 0,
        }
        
        comment_prefixes = {
            '.py': '#',
            '.js': '//',
            '.ts': '//',
            '.java': '//',
            '.cpp': '//',
            '.c': '//',
        }
        
        prefix = comment_prefixes.get(extension, '#')
        
        for line in lines:
            stripped = line.strip()
            if stripped.startswith(prefix):
                stats["comment_lines"] += 1
            elif stripped:
                stats["code_lines"] += 1
        
        return stats
    
    def _format_size(self, size_bytes: int) -> str:
        """格式化文件大小显示"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024
        return f"{size_bytes:.2f} TB"
    
    def analyze_directory(self, dir_path: str, recursive: bool = True) -> Dict[str, Any]:
        """
        分析整个目录
        
        Args:
            dir_path: 目录路径
            recursive: 是否递归子目录
            
        Returns:
            目录分析结果
        """
        path = Path(dir_path)
        
        if not path.exists() or not path.is_dir():
            return {"error": "目录不存在"}
        
        results = {
            "directory": str(path),
            "files": [],
            "summary": {
                "total_files": 0,
                "total_size": 0,
                "by_extension": {}
            }
        }
        
        # 遍历目录
        if recursive:
            file_iterator = path.rglob('*')
        else:
            file_iterator = path.glob('*')
        
        for file_path in file_iterator:
            if file_path.is_file():
                file_result = self.analyze_file(str(file_path))
                results["files"].append(file_result)
                results["summary"]["total_files"] += 1
                results["summary"]["total_size"] += file_path.stat().st_size
                
                # 按扩展名统计
                ext = file_path.suffix.lower()
                if ext not in results["summary"]["by_extension"]:
                    results["summary"]["by_extension"][ext] = {"count": 0, "size": 0}
                results["summary"]["by_extension"][ext]["count"] += 1
                results["summary"]["by_extension"][ext]["size"] += file_path.stat().st_size
        
        results["summary"]["total_size_human"] = self._format_size(results["summary"]["total_size"])
        
        logger.info(f"目录分析完成：{path.name}, 文件数：{results['summary']['total_files']}")
        
        return results
