import React, { useState, useEffect, useCallback } from 'react';
import './App.css';

import { api } from './services/ApiService';
import Header from './Components/Header';
import DocumentUpload from './Components/DocumentUpload';
import DocumentsList from './Components/DocumentList';
import QueryInterface from './Components/QueryInteface';
import { LoadingSpinner, ErrorAlert, SuccessAlert } from './Components/Utility';

const App = () => {
  const [activeTab, setActiveTab] = useState('query');
  const [sessionId, setSessionId] = useState('');
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  const loadDocuments = useCallback(async () => {
    try {
      const result = await api.getDocuments();
      if (result.success) {
        setDocuments(result.documents);
      }
    } catch (err) {
      console.error('Failed to load documents:', err);
    }
  }, []);

  useEffect(() => {
    const initializeApp = async () => {
      try {
        const sessionResult = await api.createSession();
        if (sessionResult.success) {
          setSessionId(sessionResult.session_id);
        }
        await loadDocuments();
      } catch (err) {
        setError(`Initialization failed: ${err.message}`);
      } finally {
        setLoading(false);
      }
    };

    initializeApp();
  }, [loadDocuments]);

  const handleUploadSuccess = (message) => {
    setSuccess(message);
    loadDocuments();
    setTimeout(() => setActiveTab('documents'), 1500);
  };

  const clearMessages = () => {
    setError('');
    setSuccess('');
  };

  if (loading) {
    return (
      <div className="min-vh-100 d-flex align-items-center justify-content-center bg-dark">
        <div className="text-center">
          <div className="mb-4">
            <div className="spinner-border   " style={{ width: '3rem', height: '3rem' }} role="status">
              <span className="visually-hidden">Loading...</span>
            </div>
          </div>
          <h4 className="  mb-2">Financial Intelligence RAG</h4>
          <p className="text-muted">Initializing system components...</p>
          <div className="progress mx-auto" style={{ width: '200px', height: '4px' }}>
            <div className="progress-bar progress-bar-striped progress-bar-animated bg-primary" style={{ width: '100%' }}></div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-vh-100 bg-dark  ">
      <Header
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        sessionId={sessionId}
        documents={documents}
      />

      {/* Hero Section */}
      <div className="bg-gradient-primary py-4 border-bottom border-secondary">
        <div className="container">
          <div className="row align-items-center">
            <div className="col-lg-8">
              <h1 className="display-6 fw-bold text-white mb-2">Financial Intelligence RAG System</h1>
              <p className="lead text-white-50 mb-0">Advanced document analysis and financial data extraction powered by Retrieval-Augmented Generation</p>
            </div>
            <div className="col-lg-4 text-lg-end">
              <div className="d-flex justify-content-lg-end justify-content-start mt-3 mt-lg-0">
                <div className="badge bg-success bg-opacity-20   cess me-3 p-2">
                  <i className="fas fa-circle me-1"></i>System Online
                </div>
                <div className="text-white-50 small">
                  <div>Documents: <span className="text-white fw-bold">{documents.length}</span></div>
                  <div>Session: <span className="  ">{sessionId.substring(0, 8)}...</span></div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="container-fluid py-4">
        {/* Global Messages */}
        <div className="row mb-4">
          <div className="col-12">
            <ErrorAlert error={error} onDismiss={clearMessages} />
            <SuccessAlert message={success} onDismiss={clearMessages} />
          </div>
        </div>

        {/* Tab Context Info */}
        <div className="row mb-4">
          <div className="col-12">
            <div className="card bg-dark border-secondary">
              <div className="card-body py-3">
                <div className="row align-items-center">
                  <div className="col-md-8">
                    {activeTab === 'query' && (
                      <div>
                        <h6 className=" text-light  mb-1">💡 Query Intelligence</h6>
                        <p className=" text-light mb-0 small">Ask complex questions about your financial documents. The system supports regular queries, cross-document analysis, and temporal trend analysis.</p>
                      </div>
                    )}
                    {activeTab === 'documents' && (
                      <div>
                        <h6 className="text-info mb-1">📁 Document Repository</h6>
                        <p className="text-muted mb-0 small">View and manage your uploaded financial documents. Each document is processed into chunks for efficient retrieval and analysis.</p>
                      </div>
                    )}
                    {activeTab === 'upload' && (
                      <div>
                        <h6 className="  cess mb-1">📤 Document Upload</h6>
                        <p className="text-muted mb-0 small">Upload PDF financial documents for analysis. The system will automatically process and index your documents for intelligent querying.</p>
                      </div>
                    )}
                  </div>
                  <div className="col-md-4 text-md-end">
                    <div className="d-flex justify-content-md-end justify-content-start gap-3 small text-muted">
                      <div>Processing: <span className="text-warning">AI-Powered</span></div>
                      <div className="bg-success text-white text-bold px  -2">Security: <span className="  ">Encrypted</span></div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Main Content */}
        <div className="row">
          <div className="col-12">
            {activeTab === 'upload' && (
              <DocumentUpload
                onUploadSuccess={handleUploadSuccess}
                onError={setError}
              />
            )}

            {activeTab === 'documents' && (
              <DocumentsList
                documents={documents}
                loading={false}
              />
            )}

            {activeTab === 'query' && (
              <QueryInterface
                sessionId={sessionId}
                documents={documents}
              />
            )}
          </div>
        </div>
      </div>

      <style jsx>{`
        .bg-dark { background-color: #0d1117 !important; }
        .bg-gradient-primary { 
          background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
        }
        .card { 
          transition: all 0.3s ease;
          border: 1px solid #30363d;
          background-color: #161b22;
        }
        .card:hover { 
          transform: translateY(-2px);
          box-shadow: 0 8px 25px rgba(0,0,0,0.3);
          border-color: #58a6ff;
        }
        .btn { 
          transition: all 0.2s ease;
          border-radius: 8px;
          font-weight: 500;
        }
        .btn:hover { 
          transform: translateY(-1px);
          box-shadow: 0 4px 12px rgba(0,0,0,0.2);
        }
        .form-control, .form-select {
          background-color: #21262d;
          border-color: #30363d;
          color: #e6edf3;
          transition: all 0.2s ease;
        }
        .form-control:focus, .form-select:focus {
          background-color: #21262d;
          border-color: #58a6ff;
          color: #e6edf3;
          box-shadow: 0 0 0 0.2rem rgba(88, 166, 255, 0.25);
        }
        .navbar-nav .nav-link {
          transition: all 0.2s ease;
          border-radius: 8px;
          margin: 0 4px;
        }
        .navbar-nav .nav-link:hover {
          background-color: rgba(88, 166, 255, 0.1);
          transform: translateY(-1px);
        }
        .navbar-nav .nav-link.active {
          background-color: #58a6ff;
          color: #ffffff !important;
        }
        .progress {
          background-color: #21262d;
        }
        .border-secondary {
          border-color: #30363d !important;
        }
        .text-muted {
          color: #7d8590 !important;
        }
        .list-group-item {
          background-color: #161b22;
          border-color: #30363d;
          color: #e6edf3;
          transition: all 0.2s ease;
        }
        .list-group-item:hover {
          background-color: #21262d;
          transform: translateX(4px);
        }
        @keyframes fadeInUp {
          from { opacity: 0; transform: translateY(20px); }
          to { opacity: 1; transform: translateY(0); }
        }
        .card { animation: fadeInUp 0.5s ease; }
        
        .alert-success {
          background-color: rgba(46, 160, 67, 0.1);
          border-color: #238636;
          color: #3fb950;
        }
        .alert-danger {
          background-color: rgba(248, 81, 73, 0.1);
          border-color: #da3633;
          color: #f85149;
        }
      `}</style>
    </div>
  );
};

export default App;
