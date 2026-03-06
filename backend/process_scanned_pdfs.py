#!/usr/bin/env python3
"""
扫描件PDF处理脚本
使用OCR技术提取扫描件PDF中的文本内容
"""

import os
import sys
import json
import fitz  # pymupdf
from pathlib import Path
from PIL import Image
import io

# 检查是否有OCR工具
HAS_TESSERACT = False
try:
    import pytesseract
    HAS_TESSERACT = True
except ImportError:
    pass

HAS_PDFPLUMBER = False
try:
    import pdfplumber
    HAS_PDFPLUMBER = True
except ImportError:
    pass


def extract_text_with_ocr(pdf_path: str, use_ocr: bool = True) -> str:
    """
    从PDF提取文本，如果是扫描件则使用OCR
    
    Args:
        pdf_path: PDF文件路径
        use_ocr: 是否使用OCR
        
    Returns:
        提取的文本内容
    """
    doc = fitz.open(pdf_path)
    all_text = []
    
    for page_num in range(len(doc)):
        page = doc[page_num]
        
        # 首先尝试直接提取文本
        text = page.get_text()
        
        if text.strip():
            # 有文本内容
            all_text.append(text)
        elif use_ocr and HAS_TESSERACT:
            # 没有文本，尝试OCR
            print(f"    页面 {page_num + 1}: 尝试OCR提取...")
            
            # 提高分辨率以获得更好的OCR效果
            mat = fitz.Matrix(2, 2)  # 2x缩放
            pix = page.get_pixmap(matrix=mat)
            
            # 转换为PIL Image
            img_data = pix.tobytes("png")
            img = Image.open(io.BytesIO(img_data))
            
            # OCR提取
            try:
                ocr_text = pytesseract.image_to_string(img, lang='eng')
                if ocr_text.strip():
                    all_text.append(ocr_text)
                    print(f"    页面 {page_num + 1}: OCR提取成功 ({len(ocr_text)} 字符)")
                else:
                    print(f"    页面 {page_num + 1}: OCR无文本")
            except Exception as e:
                print(f"    页面 {page_num + 1}: OCR失败 - {e}")
        else:
            print(f"    页面 {page_num + 1}: 无文本且OCR不可用")
    
    doc.close()
    return "\n\n".join(all_text)


def is_scanned_pdf(pdf_path: str) -> bool:
    """
    判断PDF是否是扫描件
    
    Args:
        pdf_path: PDF文件路径
        
    Returns:
        True如果是扫描件
    """
    doc = fitz.open(pdf_path)
    
    for page_num in range(min(3, len(doc))):  # 只检查前3页
        page = doc[page_num]
        text = page.get_text()
        images = page.get_images()
        
        # 如果有图片但没有文本，很可能是扫描件
        if len(images) > 0 and len(text.strip()) < 50:
            doc.close()
            return True
    
    doc.close()
    return False


def process_scanned_pdfs(uploads_dir: str, output_dir: str = None):
    """
    处理uploads目录中的所有扫描件PDF
    
    Args:
        uploads_dir: 上传目录路径
        output_dir: 输出目录（存储提取的文本）
    """
    uploads_path = Path(uploads_dir)
    
    if output_dir:
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
    else:
        output_path = uploads_path / "extracted_text"
        output_path.mkdir(exist_ok=True)
    
    # 找出所有PDF文件
    pdf_files = list(uploads_path.glob("*.pdf"))
    
    print(f"找到 {len(pdf_files)} 个PDF文件")
    print("=" * 80)
    
    scanned_pdfs = []
    normal_pdfs = []
    
    for pdf_file in pdf_files:
        if is_scanned_pdf(str(pdf_file)):
            scanned_pdfs.append(pdf_file)
        else:
            normal_pdfs.append(pdf_file)
    
    print(f"\n普通PDF: {len(normal_pdfs)} 个")
    print(f"扫描件PDF: {len(scanned_pdfs)} 个")
    print()
    
    # 处理扫描件
    if scanned_pdfs:
        print("=" * 80)
        print("处理扫描件PDF:")
        print("=" * 80)
        
        for pdf_file in scanned_pdfs:
            print(f"\n处理: {pdf_file.name}")
            print(f"  大小: {pdf_file.stat().st_size / 1024 / 1024:.1f} MB")
            
            if HAS_TESSERACT:
                text = extract_text_with_ocr(str(pdf_file))
                
                # 保存提取的文本
                output_file = output_path / f"{pdf_file.stem}_extracted.txt"
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(text)
                
                print(f"  ✅ 提取完成: {len(text)} 字符")
                print(f"  保存到: {output_file}")
            else:
                print("  ⚠️ Tesseract未安装，无法OCR")
                print("  请运行: brew install tesseract tesseract-lang")
    
    return scanned_pdfs, normal_pdfs


if __name__ == "__main__":
    if len(sys.argv) > 1:
        uploads_dir = sys.argv[1]
    else:
        uploads_dir = "uploads"
    
    process_scanned_pdfs(uploads_dir)