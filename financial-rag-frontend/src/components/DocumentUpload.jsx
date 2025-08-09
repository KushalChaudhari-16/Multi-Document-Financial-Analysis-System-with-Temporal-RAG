import React, { useState } from 'react';
import { Upload, FileText, Zap, Shield, Clock } from 'lucide-react';
import { api } from '../services/ApiService';
import { LoadingSpinner } from './Utility';

const DocumentUpload = ({ onUploadSuccess, onError }) => {
  const [file, setFile] = useState(null);
  const [documentName, setDocumentName] = useState('');
  const [uploading, setUploading] = useState(false);
  const [dragOver, setDragOver] = useState(false);

  const handleFileChange = (selectedFile) => {
    setFile(selectedFile);
    if (selectedFile && !documentName) {
      setDocumentName(selectedFile.name.replace('.pdf', ''));
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setDragOver(false);
    const droppedFile = e.dataTransfer.files[0];
    if (droppedFile?.type === 'application/pdf') {
      handleFileChange(droppedFile);
    }
  };

  const handleUpload = async () => {
    if (!file) return;

    setUploading(true);
    try {
      const result = await api.uploadDocument(file, documentName || null);
      if (result.success) {
        onUploadSuccess(`Document "${result.document_name}" uploaded successfully! Processed ${result.chunks_processed} chunks.`);
        setFile(null);
        setDocumentName('');
        document.getElementById('fileInput').value = '';
      } else {
        onError(result.error || 'Upload failed');
      }
    } catch (error) {
      onError(error.message);
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="row justify-content-center">
      <div className="col-xl-8">
        <div className="card border-0 shadow-sm">
          <div className="card-header bg-dark border-secondary">
            <h4 className="mb-0 d-flex align-items-center  ">
              <div className="bg-success rounded-3 p-2 me-3">
                <Upload size={20} className="text-white" />
              </div>
              Document Upload & Processing
            </h4>
          </div>
          <div className="card-body p-4">
            {/* Upload Features */}
            <div className="row g-4 mb-4">
              <div className="col-md-4">
                <div className="d-flex align-items-center">
                  <div className="bg-primary bg-opacity-10 rounded-3 p-3 me-3">
                    <Zap size={24} className="  " />
                  </div>
                  <div>
                    <h6 className="  mb-1">AI Processing</h6>
                    <small className="text-muted">Intelligent chunking & indexing</small>
                  </div>
                </div>
              </div>
              <div className="col-md-4">
                <div className="d-flex align-items-center">
                  <div className="bg-info bg-opacity-10 rounded-3 p-3 me-3">
                    <Shield size={24} className="text-info" />
                  </div>
                  <div>
                    <h6 className="  mb-1">Secure Upload</h6>
                    <small className="text-muted">Encrypted transmission</small>
                  </div>
                </div>
              </div>
              <div className="col-md-4">
                <div className="d-flex align-items-center">
                  <div className="bg-warning bg-opacity-10 rounded-3 p-3 me-3">
                    <Clock size={24} className="text-warning" />
                  </div>
                  <div>
                    <h6 className="  mb-1">Fast Processing</h6>
                    <small className="text-muted">Ready in seconds</small>
                  </div>
                </div>
              </div>
            </div>

            <form onSubmit={(e) => { e.preventDefault(); handleUpload(); }}>
              {/* File Drop Zone */}
              <div className="mb-4">
                <label className="form-label fw-medium  ">Document File</label>
                <div
                  className={`border-2 border-dashed rounded-4 p-5 text-center transition-all ${
                    dragOver ? 'border-primary bg-primary bg-opacity-10' : 'border-secondary'
                  } ${file ? 'border-success' : ''}`}
                  onDrop={handleDrop}
                  onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
                  onDragLeave={() => setDragOver(false)}
                  style={{ transition: 'all 0.2s ease' }}
                >
                  {file ? (
                    <div className="  cess">
                      <FileText size={48} className="mb-3" />
                      <h5 className=" ">{file.name}</h5>
                      <p className="text-muted mb-0">
                        {(file.size / 1024 / 1024).toFixed(1)} MB • PDF Document
                      </p>
                      <button
                        type="button"
                        className="btn btn-outline-light btn-sm mt-2"
                        onClick={() => {
                          setFile(null);
                          setDocumentName('');
                          document.getElementById('fileInput').value = '';
                        }}
                      >
                        Remove File
                      </button>
                    </div>
                  ) : (
                    <div>
                      <Upload size={48} className="text-muted mb-3" />
                      <h5 className="  mb-2">Drop your PDF here</h5>
                      <p className="text-muted mb-3">or click to browse files</p>
                      <input
                        type="file"
                        id="fileInput"
                        className="form-control d-none"
                        accept=".pdf"
                        onChange={(e) => handleFileChange(e.target.files[0])}
                        disabled={uploading}
                      />
                      <label htmlFor="fileInput" className="btn btn-outline-primary">
                        <Upload size={18} className="me-2" />
                        Choose PDF File
                      </label>
                      <div className="mt-2">
                        <small className="text-muted">Maximum file size: 100MB</small>
                      </div>
                    </div>
                  )}
                </div>
              </div>

              {/* Document Name */}
              <div className="mb-4">
                <label className="form-label fw-medium  ">Document Name (Optional)</label>
                <input
                  type="text"
                  className="form-control form-control-lg"
                  value={documentName}
                  onChange={(e) => setDocumentName(e.target.value)}
                  placeholder="Leave empty to use filename"
                  disabled={uploading}
                />
                <small className="text-muted">
                  Give your document a memorable name for easier identification
                </small>
              </div>

              {/* Upload Button */}
              <div className="d-grid gap-2">
                <button
                  type="submit"
                  className="btn btn-success btn-lg"
                  disabled={!file || uploading}
                  style={{ minHeight: '50px' }}
                >
                  {uploading ? (
                    <div className="d-flex align-items-center justify-content-center">
                      <LoadingSpinner size="sm" className="me-2" />
                      <span>Processing Document...</span>
                      <div className="ms-2">
                        <div className="progress" style={{ width: '100px', height: '4px' }}>
                          <div className="progress-bar progress-bar-striped progress-bar-animated" style={{ width: '100%' }}></div>
                        </div>
                      </div>
                    </div>
                  ) : (
                    <div className="d-flex align-items-center justify-content-center">
                      <Upload size={20} className="me-2" />
                      Upload & Process Document
                    </div>
                  )}
                </button>
              </div>
            </form>

            {/* Upload Tips */}
            <div className="mt-4 p-3 bg-dark bg-opacity-25 rounded-3">
              <h6 className="  mb-2">💡 Upload Tips</h6>
              <ul className="list-unstyled mb-0 small text-muted">
                <li className="mb-1">• Upload financial reports, statements, or analysis documents</li>
                <li className="mb-1">• Clear, text-based PDFs work best for accurate extraction</li>
                <li className="mb-1">• Processing time depends on document size and complexity</li>
                <li>• Each document is automatically chunked for optimal querying</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default DocumentUpload;
