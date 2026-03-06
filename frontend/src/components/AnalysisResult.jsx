import React from 'react'

/**
 * 分析结果展示组件（增强版）
 */
function AnalysisResult({ result }) {
  if (!result) return null

  if (result.error) {
    return (
      <div className="card" style={{ marginTop: '20px' }}>
        <h2 className="card-title">📊 分析结果</h2>
        <div className="error-message">分析失败：{result.error}</div>
      </div>
    )
  }

  // 获取文件类型显示名称
  const getFileTypeDisplay = (ext) => {
    const types = {
      '.txt': '文本文件',
      '.md': 'Markdown 文档',
      '.py': 'Python 代码',
      '.js': 'JavaScript 代码',
      '.ts': 'TypeScript 代码',
      '.jsx': 'React JSX',
      '.tsx': 'React TSX',
      '.json': 'JSON 数据',
      '.yaml': 'YAML 配置',
      '.yml': 'YAML 配置',
      '.csv': 'CSV 数据',
      '.html': 'HTML 网页',
      '.css': 'CSS 样式',
      '.xml': 'XML 数据',
      '.xlsx': 'Excel 工作簿',
      '.xls': 'Excel 97-2003',
      '.pdf': 'PDF 文档',
      '.docx': 'Word 文档',
    }
    return types[ext] || '未知类型'
  }

  return (
    <div className="card" style={{ marginTop: '20px' }}>
      <h2 className="card-title">📊 分析结果</h2>
      
      {/* 基础信息 */}
      <div className="result-section">
        <div className="result-label">文件信息</div>
        <div className="result-content">
          文件名：{result.filename}
          {'\n'}
          类型：{getFileTypeDisplay(result.extension)} ({result.extension || '未知'})
          {'\n'}
          大小：{result.size_human}
          {'\n'}
          支持：{result.supported ? '✅ 是' : '❌ 否'}
        </div>
      </div>

      {/* 元数据（Office/PDF 文件） */}
      {result.metadata && (
        <div className="result-section">
          <div className="result-label">文档元数据</div>
          <div className="result-content">
            {Object.entries(result.metadata).map(([key, value]) => (
              <div key={key}>
                {key}: {value}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* 统计信息 */}
      {result.line_count !== undefined && (
        <div className="result-section">
          <div className="result-label">内容统计</div>
          <div className="stats-grid">
            <div className="stat-item">
              <div className="stat-value">{result.line_count}</div>
              <div className="stat-label">行数</div>
            </div>
            <div className="stat-item">
              <div className="stat-value">{result.char_count}</div>
              <div className="stat-label">字符数</div>
            </div>
            <div className="stat-item">
              <div className="stat-value">{result.word_count}</div>
              <div className="stat-label">单词/词数</div>
            </div>
          </div>
        </div>
      )}

      {/* 代码统计 */}
      {result.code_stats && (
        <div className="result-section">
          <div className="result-label">代码分析</div>
          <div className="stats-grid">
            <div className="stat-item">
              <div className="stat-value">{result.code_stats.code_lines}</div>
              <div className="stat-label">代码行</div>
            </div>
            <div className="stat-item">
              <div className="stat-value">{result.code_stats.comment_lines}</div>
              <div className="stat-label">注释行</div>
            </div>
            <div className="stat-item">
              <div className="stat-value">{result.code_stats.blank_lines}</div>
              <div className="stat-label">空行</div>
            </div>
          </div>
        </div>
      )}

      {/* 文件夹分析结果 */}
      {result.summary && (
        <div className="result-section">
          <div className="result-label">文件夹概览</div>
          <div className="stats-grid">
            <div className="stat-item">
              <div className="stat-value">{result.summary.total_files}</div>
              <div className="stat-label">文件总数</div>
            </div>
            <div className="stat-item">
              <div className="stat-value">{result.summary.total_size_human}</div>
              <div className="stat-label">总大小</div>
            </div>
            <div className="stat-item">
              <div className="stat-value">{Object.keys(result.summary.by_extension).length}</div>
              <div className="stat-label">文件类型</div>
            </div>
          </div>
          
          {/* 按扩展名统计 */}
          {result.summary.by_extension && (
            <div style={{ marginTop: '16px' }}>
              <div className="result-label">文件类型分布</div>
              <div className="result-content">
                {Object.entries(result.summary.by_extension)
                  .sort((a, b) => b[1].count - a[1].count)
                  .slice(0, 10)
                  .map(([ext, stats]) => (
                    <div key={ext}>
                      {ext}: {stats.count} 个文件 ({(stats.size / 1024).toFixed(2)} KB)
                    </div>
                  ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* 内容预览 */}
      {result.content && (
        <div className="result-section">
          <div className="result-label">内容预览（前 500 字符）</div>
          <div className="result-content" style={{ maxHeight: '300px', overflow: 'auto' }}>
            {result.content.slice(0, 500)}
            {result.content.length > 500 && '\n\n...（内容已截断）'}
          </div>
        </div>
      )}
    </div>
  )
}

export default AnalysisResult
