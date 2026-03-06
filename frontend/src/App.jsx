import React, { useState, useCallback, useEffect } from 'react'
import FileUpload from './components/FileUpload.jsx'
import ChatBox from './components/ChatBox.jsx'
import AnalysisResult from './components/AnalysisResult.jsx'
import FileList from './components/FileList.jsx'
import TagManager from './components/TagManager.jsx'
import { queryKnowledgeBase, getFiles, deleteFile, searchTags } from './api/client.js'

/**
 * SFC-Bot 主应用组件
 * 
 * 功能：
 * - 文件上传
 * - AI 分析
 * - 智能问答
 */
function App() {
  // 状态管理
  const [uploadedFiles, setUploadedFiles] = useState([])
  const [analysisResult, setAnalysisResult] = useState(null)
  const [chatMessages, setChatMessages] = useState([
    {
      id: 1,
      sender: 'ai',
      content: '你好！我是 SFC-Bot，你的 AI 文件分析助手。📁 上传文件后，我会自动建立知识库，然后根据文件内容回答你的问题。支持批量上传多个文件或整个文件夹！',
      timestamp: new Date().toISOString(),
    },
  ])
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState(null)
  const [fileList, setFileList] = useState([])

  // 加载文件列表
  useEffect(() => {
    getFiles()
      .then(data => setFileList(data.files || []))
      .catch(err => console.error('获取文件列表失败:', err))
  }, [])

  // 刷新文件列表
  const refreshFileList = useCallback(() => {
    getFiles()
      .then(data => setFileList(data.files || []))
      .catch(err => console.error('获取文件列表失败:', err))
  }, [])

  // 处理删除文件
  const handleDeleteFile = useCallback(async (filename) => {
    try {
      await deleteFile(filename)
      setFileList(prev => prev.filter(f => f.name !== filename))
      setChatMessages(prev => [...prev, {
        id: Date.now(),
        sender: 'system',
        content: `文件 "${filename}" 已删除。`,
        timestamp: new Date().toISOString(),
      }])
    } catch (err) {
      setError(err.message)
    }
  }, [])

  /**
   * 处理文件上传成功
   */
  const handleFileUploadSuccess = useCallback((result) => {
    setUploadedFiles(prev => [...prev, result])
    setAnalysisResult(result.analysis)
    setError(null)
    
    // 刷新文件列表
    refreshFileList()
    
    // 添加系统消息
    const kbInfo = result.knowledge_base ? `，已添加 ${result.knowledge_base.chunk_count} 个文本块到知识库` : ''
    setChatMessages(prev => [...prev, {
      id: Date.now(),
      sender: 'system',
      content: `文件 "${result.filename}" 上传成功${kbInfo}。`,
      timestamp: new Date().toISOString(),
    }])
  }, [refreshFileList])

  /**
   * 处理上传错误
   */
  const handleFileUploadError = useCallback((err) => {
    setError(err.message)
    setChatMessages(prev => [...prev, {
      id: Date.now(),
      sender: 'system',
      content: `上传失败：${err.message}`,
      timestamp: new Date().toISOString(),
      isError: true,
    }])
  }, [])

  /**
   * 处理聊天消息
   */
  const handleChatMessage = useCallback(async (message) => {
    setIsLoading(true)
    
    try {
      // 添加用户消息
      const userMsg = {
        id: Date.now(),
        sender: 'user',
        content: message,
        timestamp: new Date().toISOString(),
      }
      setChatMessages(prev => [...prev, userMsg])
      
      // 调用知识库查询 API
      const response = await queryKnowledgeBase(message)
      const aiMsg = {
        id: Date.now() + 1,
        sender: 'ai',
        content: response.data.answer,
        timestamp: new Date().toISOString(),
        sources: response.data.sources || [],
      }
      
      setChatMessages(prev => [...prev, aiMsg])
      
    } catch (err) {
      setError(err.message)
      setChatMessages(prev => [...prev, {
        id: Date.now(),
        sender: 'system',
        content: `发送失败：${err.message}`,
        timestamp: new Date().toISOString(),
        isError: true,
      }])
    } finally {
      setIsLoading(false)
    }
  }, [])

  /**
   * 清除错误
   */
  const clearError = useCallback(() => {
    setError(null)
  }, [])

  /**
   * 处理标签搜索
   */
  const handleTagSearch = useCallback(async (searchResults) => {
    setIsLoading(true)
    
    try {
      const userMsg = {
        id: Date.now(),
        sender: 'user',
        content: `搜索标签：${searchResults.results.map(r => r.filename).join(', ')}`,
        timestamp: new Date().toISOString(),
      }
      setChatMessages(prev => [...prev, userMsg])
      
      // 根据标签搜索结果生成回答
      const files = searchResults.results || []
      const aiMsg = {
        id: Date.now() + 1,
        sender: 'ai',
        content: `找到 ${files.length} 个匹配的文件：\n\n` + 
          files.map((f, i) => `${i + 1}. **${f.filename}**\n   标签：${f.tags?.join(', ') || '无'}`).join('\n\n'),
        timestamp: new Date().toISOString(),
        sources: files.map(f => ({ filename: f.filename, tags: f.tags })),
      }
      
      setChatMessages(prev => [...prev, aiMsg])
      
    } catch (err) {
      setError(err.message)
    } finally {
      setIsLoading(false)
    }
  }, [])

  return (
    <div className="app-container">
      {/* 头部 */}
      <header className="app-header">
        <h1>🤖 SFC-Bot</h1>
        <p>AI 文件分析 · 上传文件，智能分析，随时提问</p>
      </header>

      {/* 错误提示 */}
      {error && (
        <div className="error-message">
          {error}
          <button 
            onClick={clearError}
            style={{ float: 'right', background: 'none', border: 'none', cursor: 'pointer', color: 'inherit' }}
          >
            ✕
          </button>
        </div>
      )}

      {/* 主内容区：左侧边栏 + 右侧大对话框 */}
      <main className="main-content">
        {/* 左侧：文件上传与列表 + 标签管理 */}
        <div className="left-column">
          <FileUpload
            onUploadSuccess={handleFileUploadSuccess}
            onUploadError={handleFileUploadError}
            isLoading={isLoading}
          />
          <TagManager onTagSearch={handleTagSearch} />
          <FileList
            files={fileList}
            onDelete={handleDeleteFile}
            isLoading={isLoading}
          />
          {analysisResult && (
            <AnalysisResult result={analysisResult} />
          )}
        </div>

        {/* 右侧：大对话框（豆包风格） */}
        <div className="right-column">
          <ChatBox
            messages={chatMessages}
            onSendMessage={handleChatMessage}
            isLoading={isLoading}
          />
        </div>
      </main>
    </div>
  )
}

export default App
