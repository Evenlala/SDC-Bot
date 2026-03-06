import React, { useState, useEffect } from 'react'
import { getFiles, getKnowledgeBaseStats } from '../api/client.js'

/**
 * 文件列表组件（新增）
 * 
 * 功能：
 * - 显示已上传文件列表
 * - 显示知识库统计信息
 * - 支持删除文件
 */
function FileList({ files = [], onDelete, isLoading }) {
  const [kbStats, setKbStats] = useState(null)
  const [activeTab, setActiveTab] = useState('files') // 'files' or 'knowledge'

  useEffect(() => {
    // 获取知识库统计
    getKnowledgeBaseStats()
      .then(data => setKbStats(data.data))
      .catch(err => console.error('获取知识库统计失败:', err))
  }, [])

  return (
    <div className="card" style={{ marginTop: '16px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
        <h2 className="card-title" style={{ margin: 0 }}>📚 已上传文件</h2>
        
        {/* 标签切换 */}
        <div style={{ display: 'flex', gap: '8px' }}>
          <button
            className={`btn ${activeTab === 'files' ? 'btn-primary' : 'btn-secondary'}`}
            onClick={() => setActiveTab('files')}
            style={{ padding: '6px 12px', fontSize: '14px' }}
          >
            文件列表
          </button>
          <button
            className={`btn ${activeTab === 'knowledge' ? 'btn-primary' : 'btn-secondary'}`}
            onClick={() => setActiveTab('knowledge')}
            style={{ padding: '6px 12px', fontSize: '14px' }}
          >
            知识库统计
          </button>
        </div>
      </div>

      {activeTab === 'files' ? (
        <div className="file-list-container">
          {files.length === 0 ? (
            <div style={{ 
              textAlign: 'center', 
              padding: '24px', 
              color: 'var(--text-secondary)',
              background: 'rgba(255,255,255,0.05)',
              borderRadius: '8px'
            }}>
              <div style={{ fontSize: '48px', marginBottom: '12px' }}>📁</div>
              <p>暂无已上传文件</p>
              <p style={{ fontSize: '14px', opacity: 0.7 }}>
                上传文件后，它们将自动添加到知识库
              </p>
            </div>
          ) : (
            <div className="file-list">
              {files.map((file, index) => (
                <div key={index} className="file-item" style={{
                  background: 'rgba(255,255,255,0.05)',
                  borderRadius: '8px',
                  padding: '12px 16px',
                  marginBottom: '8px',
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center'
                }}>
                  <div className="file-info" style={{ flex: 1 }}>
                    <div className="file-name" style={{ 
                      fontWeight: 'bold',
                      display: 'flex',
                      alignItems: 'center',
                      gap: '8px'
                    }}>
                      <span>📄</span>
                      {file.name || file.filename}
                    </div>
                    <div className="file-meta" style={{ 
                      fontSize: '12px', 
                      opacity: 0.7,
                      marginTop: '4px',
                      marginLeft: '24px'
                    }}>
                      {file.type === 'folder' 
                        ? `${file.file_count} 个文件` 
                        : file.size 
                          ? `${(file.size / 1024).toFixed(1)} KB` 
                          : ''
                      }
                    </div>
                  </div>
                  
                  <div className="file-actions">
                    <button
                      className="btn btn-danger"
                      onClick={() => onDelete && onDelete(file.name || file.filename)}
                      style={{ 
                        padding: '4px 12px', 
                        fontSize: '12px',
                        marginLeft: '8px'
                      }}
                      disabled={isLoading}
                    >
                      删除
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
          
          {/* 文件数量统计 */}
          {files.length > 0 && (
            <div style={{
              marginTop: '16px',
              padding: '12px',
              background: 'rgba(255,255,255,0.05)',
              borderRadius: '8px',
              fontSize: '14px',
              textAlign: 'center',
              color: 'var(--success-color)'
            }}>
              共 {files.length} 个文件
            </div>
          )}
        </div>
      ) : (
        <div className="knowledge-stats">
          {kbStats ? (
            <>
              <div style={{ 
                display: 'grid', 
                gridTemplateColumns: 'repeat(2, 1fr)', 
                gap: '16px',
                marginBottom: '16px'
              }}>
                <div style={{
                  background: 'rgba(255,255,255,0.05)',
                  borderRadius: '12px',
                  padding: '20px',
                  textAlign: 'center'
                }}>
                  <div style={{ fontSize: '36px', fontWeight: 'bold', color: 'var(--accent-color)' }}>
                    {kbStats.total_files}
                  </div>
                  <div style={{ fontSize: '14px', opacity: 0.7, marginTop: '4px' }}>
                    索引文件数
                  </div>
                </div>
                
                <div style={{
                  background: 'rgba(255,255,255,0.05)',
                  borderRadius: '12px',
                  padding: '20px',
                  textAlign: 'center'
                }}>
                  <div style={{ fontSize: '36px', fontWeight: 'bold', color: 'var(--success-color)' }}>
                    {kbStats.total_chunks}
                  </div>
                  <div style={{ fontSize: '14px', opacity: 0.7, marginTop: '4px' }}>
                    文本块数
                  </div>
                </div>
              </div>

              {/* 文件详情列表 */}
              {kbStats.files && kbStats.files.length > 0 && (
                <div>
                  <h3 style={{ fontSize: '16px', marginBottom: '12px', opacity: 0.9 }}>
                    📋 索引文件详情
                  </h3>
                  {kbStats.files.map((file, idx) => (
                    <div key={idx} style={{
                      background: 'rgba(255,255,255,0.05)',
                      borderRadius: '8px',
                      padding: '12px 16px',
                      marginBottom: '8px',
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center'
                    }}>
                      <div>
                        <div style={{ fontWeight: 'bold' }}>📄 {file.filename}</div>
                        <div style={{ fontSize: '12px', opacity: 0.7, marginTop: '4px' }}>
                          创建时间：{new Date(file.created_at).toLocaleString('zh-CN')}
                        </div>
                      </div>
                      <div style={{
                        background: 'var(--accent-color)',
                        color: 'white',
                        padding: '4px 12px',
                        borderRadius: '12px',
                        fontSize: '14px',
                        fontWeight: 'bold'
                      }}>
                        {file.chunk_count} 块
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </>
          ) : (
            <div style={{ textAlign: 'center', padding: '24px', opacity: 0.7 }}>
              加载中...
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export default FileList