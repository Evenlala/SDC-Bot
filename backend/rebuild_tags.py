# -*- coding: utf-8 -*-
"""
为现有知识库文件批量生成标签
"""

import sys
import json
from pathlib import Path

# 添加父目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from services.knowledge_base import get_knowledge_base
from services.tag_service import get_tag_service

def rebuild_tags():
    """重新为所有知识库文件生成标签"""
    
    kb = get_knowledge_base()
    tag_service = get_tag_service()
    
    print(f"知识库中有 {len(kb.index)} 个文件")
    print(f"当前标签库中有 {len(tag_service.tag_index['files'])} 个文件标签")
    
    # 为每个文件生成标签
    for file_id, file_data in kb.index.items():
        filename = file_data['filename']
        
        # 检查是否已有标签
        if file_id in tag_service.tag_index['files']:
            print(f"✓ 已有标签：{filename}")
            continue
        
        # 读取第一个文本块作为内容样本
        chunks = file_data.get('chunks', [])
        if not chunks:
            print(f"⚠️ 无文本块：{filename}")
            continue
        
        # 从知识库获取内容
        first_chunk = chunks[0]
        if first_chunk not in kb.chunks:
            print(f"⚠️ 文本块不存在：{filename}")
            continue
        
        content = kb.chunks[first_chunk]['content']
        
        # 生成标签
        print(f"🏷️  生成标签：{filename}")
        result = tag_service.add_file_tags(file_id, filename, content)
        
        if result.get('success'):
            tags = result.get('tags', [])
            print(f"   → {len(tags)} 个标签：{', '.join(tags[:5])}...")
    
    print(f"\n✅ 标签重建完成！")
    print(f"总标签数：{len(tag_service.tag_index['tag_counts'])}")
    print(f"总文件数：{len(tag_service.tag_index['files'])}")

if __name__ == '__main__':
    rebuild_tags()
