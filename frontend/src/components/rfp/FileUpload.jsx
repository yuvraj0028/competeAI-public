import React, { useCallback, useState } from 'react'
import { Upload, File, X } from 'lucide-react'

export const FileUpload = ({ onFileSelected, onTextExtracted, fileName, fileType }) => {
  const [dragging, setDragging] = useState(false)
  const [error, setError] = useState(null)

  const processFile = (file) => {
    setError(null)
    const MAX_SIZE = 15 * 1024 * 1024
    if (file.size > MAX_SIZE) {
      setError(`File too large (${(file.size / 1024 / 1024).toFixed(1)} MB). Maximum: 15 MB`)
      return
    }
    const ext = file.name.split('.').pop().toLowerCase()
    if (!['pdf', 'docx', 'txt'].includes(ext)) {
      setError(`Unsupported file type: .${ext}. Accepted: .pdf, .docx, .txt`)
      return
    }
    if (ext === 'txt') {
      const reader = new FileReader()
      reader.onload = () => {
        if (reader.result && reader.result.length > 100000) {
          setError('Text file too large. Maximum: 100,000 characters')
          return
        }
        onTextExtracted(reader.result)
      }
      reader.readAsText(file)
    } else {
      onFileSelected(file)
    }
  }

  const processFile = (file) => {
    const ext = file.name.split('.').pop().toLowerCase()
    if (ext === 'txt') {
      const reader = new FileReader()
      reader.onload = () => onTextExtracted(reader.result)
      reader.readAsText(file)
    } else {
      onFileSelected(file)
    }
  }

  return (
    <div
      className={`rfp-file-upload ${dragging ? 'drag-over' : ''}`}
      onDragOver={(e) => { e.preventDefault(); setDragging(true) }}
      onDragLeave={() => setDragging(false)}
      onDrop={handleDrop}
    >
      {error && <div className="rfp-upload-error">{error}</div>}
      {fileName ? (
        <div className="rfp-file-selected">
          <div className="rfp-file-selected-info">
            <File size={20} />
            <div>
              <strong>{fileName}</strong>
              <span>.{fileType}</span>
            </div>
          </div>
          <button className="rfp-file-remove" onClick={() => onFileSelected(null)}>
            <X size={16} />
          </button>
        </div>
      ) : (
        <>
          <Upload size={24} className="rfp-upload-icon" />
          <p>Drag & drop a PDF, DOCX, or TXT file here</p>
          <span className="rfp-upload-or">or</span>
        </>
      )}
      <label className="rfp-file-label">
        <File size={16} />
        {fileName ? 'Change File' : 'Browse Files'}
        <input type="file" accept=".pdf,.docx,.txt" onChange={handleFileSelect} hidden />
      </label>
    </div>
  )
}
