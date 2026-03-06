import React, { useState, useRef, useEffect } from 'react'

/**
 * 聊天对话框组件
 * 
 * 功能：
 * - 显示对话历史
 * - 发送消息
 * - 加载状态
 */
function ChatBox({ messages, onSendMessage, isLoading }) {
  const [inputValue, setInputValue] = useState('')
  const messagesEndRef = useRef(null)
  const inputRef = useRef(null)

  /**
   * 滚动到底部
   */
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  /**
   * 格式化时间显示
   */
  const formatTime = (timestamp) => {
    const date = new Date(timestamp)
    return date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
  }

  /**
   * 处理发送消息
   */
  const handleSend = () => {
    const message = inputValue.trim()
    if (!message || isLoading) return
    
    onSendMessage(message)
    setInputValue('')
  }

  /**
   * 处理键盘事件
   */
  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  /**
   * 获取消息样式
   */
  const getMessageStyle = (sender) => {
    switch (sender) {
      case 'user':
        return 'message message-user'
      case 'ai':
        return 'message message-ai'
      case 'system':
        return 'message message-system'
      default:
        return 'message'
    }
  }

  /**
   * 获取发送者显示名称
   */
  const getSenderName = (sender) => {
    switch (sender) {
      case 'user':
        return '你'
      case 'ai':
        return '🤖 SFC-Bot'
      case 'system':
        return '系统'
      default:
        return sender
    }
  }

  /**
   * 渲染引用来源
   */
  const renderSources = (sources) => {
    if (!sources || sources.length === 0) return null
    
    return (
      <div className="message-sources" style={{ 
        marginTop: '12px', 
        paddingTop: '12px', 
        borderTop: '1px solid var(--border-color)',
        fontSize: '0.85em',
        color: 'var(--text-secondary)'
      }}>
        <div style={{ fontWeight: '600', marginBottom: '8px', color: 'var(--text-primary)' }}>
          📚 参考来源
        </div>
        {sources.map((source, idx) => (
          <div key={idx} style={{ 
            marginBottom: '6px',
            padding: '6px 10px',
            background: 'var(--bg-color)',
            borderRadius: '6px'
          }}>
            <span style={{ color: 'var(--success-color)' }}>✓ {source.filename}</span>
            {source.relevance_score != null && (
              <span style={{ marginLeft: '8px', opacity: 0.8 }}>
                (相关度：{source.relevance_score})
              </span>
            )}
          </div>
        ))}
      </div>
    )
  }

  return (
    <div className="chat-wrapper">
      <div className="card">
        <h2 className="card-title">💬 智能对话</h2>
        
        <div className="chat-container">
          {/* 消息列表 */}
          <div className="chat-messages">
            {messages.map((msg) => (
              <div
                key={msg.id}
                className={getMessageStyle(msg.sender)}
                style={msg.isError ? { borderColor: 'var(--error-color)', borderWidth: '2px' } : {}}
              >
                <div className="message-sender">
                  {getSenderName(msg.sender)} · {formatTime(msg.timestamp)}
                </div>
                <div className="message-content">
                  {msg.content}
                  {msg.sources && renderSources(msg.sources)}
                </div>
              </div>
            ))}
            
            {isLoading && (
              <div className="message message-ai">
                <div className="message-sender">🤖 SFC-Bot</div>
                <div className="message-content">
                  <div className="loading">
                    <div className="spinner"></div>
                    <span style={{ marginLeft: '8px' }}>思考中...</span>
                  </div>
                </div>
              </div>
            )}
            
            <div ref={messagesEndRef} />
          </div>

          {/* 底部输入区 */}
          <div className="chat-input-wrap">
            <div className="chat-input-area">
              <input
                ref={inputRef}
                type="text"
                className="chat-input"
                placeholder="输入问题，按 Enter 发送..."
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
                onKeyPress={handleKeyPress}
                disabled={isLoading}
              />
              <button
                className="btn btn-primary"
                onClick={handleSend}
                disabled={!inputValue.trim() || isLoading}
              >
                发送
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default ChatBox
