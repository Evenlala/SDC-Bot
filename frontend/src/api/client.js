/**
 * API 客户端（增强版）
 */

const API_BASE = '/api/v1';

async function request(url, options = {}) {
  const defaultOptions = {
    headers: { 'Content-Type': 'application/json' },
  };

  const config = { ...defaultOptions, ...options };

  try {
    const response = await fetch(`${API_BASE}${url}`, config);
    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || '请求失败');
    }

    return data;
  } catch (error) {
    console.error('API 请求错误:', error);
    throw error;
  }
}

/**
 * 上传单个文件
 */
export async function uploadFile(file) {
  const formData = new FormData();
  formData.append('file', file);

  try {
    const response = await fetch(`${API_BASE}/upload`, {
      method: 'POST',
      body: formData,
    });

    // 检查响应是否为空
    const text = await response.text();
    if (!text) {
      throw new Error('服务器返回空响应');
    }

    let data;
    try {
      data = JSON.parse(text);
    } catch (parseError) {
      console.error('JSON解析失败，原始响应:', text);
      throw new Error(`服务器响应格式错误: ${text.substring(0, 100)}`);
    }

    if (!response.ok) {
      throw new Error(data.detail || '上传失败');
    }

    return data;
  } catch (error) {
    console.error('上传文件错误:', error);
    throw error;
  }
}

/**
 * 批量上传文件
 */
export async function uploadFiles(files) {
  const formData = new FormData();
  files.forEach(file => {
    formData.append('files', file);
  });

  const response = await fetch(`${API_BASE}/upload-directory`, {
    method: 'POST',
    body: formData,
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || '批量上传失败');
  }

  return data;
}

/**
 * 上传文件夹
 */
export async function uploadFolder(files, folderName) {
  const formData = new FormData();
  files.forEach(file => {
    formData.append('files', file);
  });
  formData.append('folder_name', folderName);

  const response = await fetch(`${API_BASE}/upload-folder`, {
    method: 'POST',
    body: formData,
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || '文件夹上传失败');
  }

  return data;
}

/**
 * 上传 ZIP 文件
 */
export async function uploadZip(file) {
  const formData = new FormData();
  formData.append('file', file);

  const response = await fetch(`${API_BASE}/upload-zip`, {
    method: 'POST',
    body: formData,
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || 'ZIP 上传失败');
  }

  return data;
}

/**
 * 分析内容
 */
export async function analyzeContent(content, question = '') {
  return request('/analyze', {
    method: 'POST',
    body: JSON.stringify({ content, question }),
  });
}

/**
 * 发送聊天消息
 */
export async function sendMessage(message, context = []) {
  return request('/chat', {
    method: 'POST',
    body: JSON.stringify({ message, context }),
  });
}

/**
 * 获取已上传文件列表
 */
export async function getFiles() {
  return request('/files');
}

/**
 * 删除文件
 */
export async function deleteFile(filename) {
  return request(`/files/${filename}`, {
    method: 'DELETE',
  });
}

/**
 * 健康检查
 */
export async function healthCheck() {
  return request('/health');
}

/**
 * 知识库查询（基于已上传文件回答问题）
 */
export async function queryKnowledgeBase(question) {
  return request('/knowledge-base/query', {
    method: 'POST',
    body: JSON.stringify({ question }),
  });
}

/**
 * 搜索知识库
 */
export async function searchKnowledgeBase(q, top_k = 5) {
  return request(`/knowledge-base/search?q=${encodeURIComponent(q)}&top_k=${top_k}`);
}

/**
 * 获取知识库统计
 */
export async function getKnowledgeBaseStats() {
  return request('/knowledge-base/stats');
}

/**
 * 重新索引知识库
 */
export async function reindexKnowledgeBase() {
  return request('/knowledge-base/reindex', {
    method: 'POST',
  });
}

// ==================== 标签管理 API ====================

/**
 * 获取所有标签
 */
export async function getTags(category = null) {
  const url = category ? `/tags?category=${category}` : '/tags';
  return request(url);
}

/**
 * 获取标签建议
 */
export async function suggestTags(query) {
  return request(`/tags/suggest?query=${encodeURIComponent(query)}`);
}

/**
 * 按标签搜索
 */
export async function searchTags(tags, matchAll = false) {
  return request('/tags/search', {
    method: 'POST',
    body: JSON.stringify({ tags, match_all: matchAll }),
  });
}

/**
 * 获取文件标签
 */
export async function getFileTags(fileId) {
  return request(`/tags/file/${encodeURIComponent(fileId)}`);
}

/**
 * 为文件添加标签
 */
export async function addFileTags(fileId, tags) {
  return request(`/tags/file/${encodeURIComponent(fileId)}/add`, {
    method: 'POST',
    body: JSON.stringify({ file_id: fileId, tags }),
  });
}

/**
 * 移除文件标签
 */
export async function removeFileTag(fileId, tag) {
  return request(`/tags/file/${encodeURIComponent(fileId)}/remove/${encodeURIComponent(tag)}`, {
    method: 'DELETE',
  });
}
