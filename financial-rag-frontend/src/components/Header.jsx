import React from 'react';
import { BarChart3, MessageSquare, FileText, Upload, Zap, Database } from 'lucide-react';

const Header = ({ activeTab, setActiveTab, sessionId, documents }) => (
  <nav className="navbar navbar-expand-lg navbar-dark bg-dark border-bottom border-secondary sticky-top">
    <div className="container-fluid">
      <a className="navbar-brand d-flex align-items-center fw-bold" href="#">
        <div className="bg-primary rounded-3 p-2 me-3">
          <BarChart3 size={20} className="text-white" />
        </div>
        <div>
          <div className="fs-5">FinRAG Intelligence</div>
          <small className="text-muted d-block" style={{fontSize: '0.75rem', lineHeight: '1'}}>
            Advanced Financial Analysis
          </small>
        </div>
      </a>

      <button className="navbar-toggler border-0" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
        <span className="navbar-toggler-icon"></span>
      </button>

      <div className="collapse navbar-collapse" id="navbarNav">
        <ul className="navbar-nav me-auto mb-2 mb-lg-0">
          <li className="nav-item">
            <button
              className={`nav-link btn btn-link d-flex align-items-center px-3 py-2 ${activeTab === 'query' ? 'active' : ''}`}
              onClick={() => setActiveTab('query')}
            >
              <MessageSquare size={18} className="me-2" />
              <div>
                <div>Query</div>
                <small className="d-block text-muted" style={{fontSize: '0.7rem'}}>AI Analysis</small>
              </div>
            </button>
          </li>
          <li className="nav-item">
            <button
              className={`nav-link btn btn-link d-flex align-items-center px-3 py-2 ${activeTab === 'documents' ? 'active' : ''}`}
              onClick={() => setActiveTab('documents')}
            >
              <FileText size={18} className="me-2" />
              <div>
                <div>Documents</div>
                <small className="d-block text-muted" style={{fontSize: '0.7rem'}}>
                  {documents.length} files
                </small>
              </div>
            </button>
          </li>
          <li className="nav-item">
            <button
              className={`nav-link btn btn-link d-flex align-items-center px-3 py-2 ${activeTab === 'upload' ? 'active' : ''}`}
              onClick={() => setActiveTab('upload')}
            >
              <Upload size={18} className="me-2" />
              <div>
                <div>Upload</div>
                <small className="d-block text-muted" style={{fontSize: '0.7rem'}}>Add Documents</small>
              </div>
            </button>
          </li>
        </ul>

        <div className="d-flex align-items-center">
          <div className="me-4 d-none d-md-block">
            <div className="d-flex align-items-center gap-3">
              <div className="d-flex align-items-center   cess">
                <Zap size={14} className="me-1" />
                <small>Live</small>
              </div>
              <div className="d-flex align-items-center text-info">
                <Database size={14} className="me-1" />
                <small>{documents.length} docs</small>
              </div>
            </div>
          </div>
          
          {sessionId && (
            <div className="badge bg-primary bg-opacity-20    px-3 py-2">
              <small className="d-flex align-items-center">
                <div className="bg-primary rounded-circle me-2" style={{width: '6px', height: '6px'}}></div>
                Session: {sessionId.substring(0, 8)}
              </small>
            </div>
          )}
        </div>
      </div>
    </div>
  </nav>
);

export default Header;