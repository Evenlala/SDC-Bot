import React, { useState, useCallback, useRef } from 'react'
import { uploadFile, uploadFiles, uploadFolder } from '../api/client.js'

/**
 * 文件上传组件（增强版）
 * 
 * 功能：
 * - 拖拽上传（文件/文件夹）
 * - 点击选择上传
 * - 批量上传
 * - 文件夹上传
 */
function FileUpload({ onUploadSuccess, onUploadError, isLoading }) {
  const [isDragOver, setIsDragOver] = useState(false)
  const [uploadingFiles, setUploadingFiles] = useState([])
  const fileInputRef = useRef(null)
  const folderInputRef = useRef(null)

  /**
   * 处理文件/文件夹上传
   */
  const handleUpload = useCallback(async (files, folderName = null) => {
    const fileArray = Array.from(files)
    
    if (fileArray.length === 0) return

    setUploadingFiles(fileArray.map(f => ({ name: f.name, status: 'uploading' })))

    try {
      let result
      if (folderName) {
        // 文件夹上传
        result = await uploadFolder(fileArray, folderName)
      } else if (fileArray.length === 1) {
        // 单个文件
        result = await uploadFile(fileArray[0])
      } else {
        // 批量文件
        result = await uploadFiles(fileArray)
      }
      
      onUploadSuccess(result)
      setUploadingFiles([])
    } catch (err) {
      setUploadingFiles([])
      onUploadError(err)
    }
  }, [onUploadSuccess, onUploadError])

  /**
   * 处理拖拽事件
   */
  const handleDragEnter = useCallback((e) => {
    e.preventDefault()
    e.stopPropagation()
    setIsDragOver(true)
  }, [])

  const handleDragLeave = useCallback((e) => {
    e.preventDefault()
    e.stopPropagation()
    setIsDragOver(false)
  }, [])

  const handleDragOver = useCallback((e) => {
    e.preventDefault()
    e.stopPropagation()
  }, [])

  const handleDrop = useCallback((e) => {
    e.preventDefault()
    e.stopPropagation()
    setIsDragOver(false)
    
    const items = e.dataTransfer.items
    const files = []
    let folderName = null
    
    // 检查是否有文件夹
    if (items) {
      for (let i = 0; i < items.length; i++) {
        const item = items[i].webkitGetAsEntry()
        if (item) {
          if (item.isFile) {
            files.push(items[i].getAsFile())
          } else if (item.isDirectory) {
            // 文件夹上传
            folderName = item.name
            // 注意：需要 webkitEntries API 支持
            // 这里简化处理，只获取顶层文件
          }
        }
      }
    }
    
    if (files.length > 0) {
      handleUpload(files, folderName)
    }
  }, [handleUpload])

  /**
   * 处理文件选择
   */
  const handleFileSelect = useCallback((e) => {
    const files = e.target.files
    handleUpload(files)
    e.target.value = ''
  }, [handleUpload])

  /**
   * 处理文件夹选择
   */
  const handleFolderSelect = useCallback((e) => {
    const files = e.target.files
    const folderName = files[0]?.webkitRelativePath?.split('/')[0] || 'uploaded_folder'
    handleUpload(files, folderName)
    e.target.value = ''
  }, [handleUpload])

  const handleClick = useCallback(() => {
    fileInputRef.current?.click()
  }, [])

  const handleFolderClick = useCallback(() => {
    folderInputRef.current?.click()
  }, [])

  return (
    <div className="card">
      <h2 className="card-title">📁 上传文件/文件夹</h2>
      
      {/* 拖拽上传区 */}
      <div
        className={`upload-area ${isDragOver ? 'dragover' : ''}`}
        onDragEnter={handleDragEnter}
        onDragLeave={handleDragLeave}
        onDragOver={handleDragOver}
        onDrop={handleDrop}
        style={{ opacity: isLoading ? 0.5 : 1, pointerEvents: isLoading ? 'none' : 'auto' }}
      >
        <div className="upload-icon">📤</div>
        <div className="upload-text">
          {isDragOver ? '释放以上传' : '拖拽文件或文件夹到此处'}
        </div>
        <div className="upload-hint">
          支持：Excel (.xlsx/.xls)、PDF、Word (.docx)、文本、代码文件等
        </div>
        <div className="upload-hint" style={{ marginTop: '12px' }}>
          <button className="btn btn-secondary" onClick={handleClick} style={{ marginRight: '8px' }}>
            选择文件
          </button>
          <button className="btn btn-secondary" onClick={handleFolderClick}>
            选择文件夹
          </button>
        </div>
      </div>

      {/* 隐藏的文件输入 */}
      <input
        ref={fileInputRef}
        type="file"
        className="file-input-hidden"
        onChange={handleFileSelect}
        multiple
        accept=".txt,.md,.py,.js,.ts,.jsx,.tsx,.json,.yaml,.yml,.csv,.html,.css,.java,.cpp,.c,.h,.xml,.xlsx,.xls,.pdf,.docx"
      />
      
      {/* 隐藏的文件夹输入 */}
      <input
        ref={folderInputRef}
        type="file"
        className="file-input-hidden"
        onChange={handleFolderSelect}
        multiple
        webkitdirectory="true"
        directory="true"
      />

      {/* 上传中的文件列表 */}
      {uploadingFiles.length > 0 && (
        <div className="file-list">
          {uploadingFiles.map((file, index) => (
            <div key={index} className="file-item">
              <div className="file-info">
                <div className="file-name">{file.name}</div>
              </div>
              <div className="file-status status-uploading">
                上传中...
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

export default FileUpload
