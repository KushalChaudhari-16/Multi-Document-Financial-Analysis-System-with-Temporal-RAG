// src/components/DocumentsList.jsx
import React from 'react';
import { FileText, Calendar, Hash, Layers, TrendingUp } from 'lucide-react';
import { LoadingSpinner } from './Utility';

const DocumentsList = ({ documents, loading }) => {
  if (loading) return <LoadingSpinner size="lg" />;

  return (
    <div>
      <div className="row mb-4">
        <div className="col-12">
          <div className="card border-0 shadow-sm">
            <div className="card-header bg-dark border-secondary d-flex justify-content-between align-items-center">
              <h4 className="mb-0 d-flex align-items-center  ">
                <div className="bg-info rounded-3 p-2 me-3">
                  <FileText size={20} className="text-white" />
                </div>
                Document Repository
                <span className="badge bg-primary ms-3">{documents.length} Documents</span>
              </h4>
              <div className="d-flex align-items-center">
                <TrendingUp size={18} className="  cess me-2" />
                <small className="text-muted">Analytics Ready</small>
              </div>
            </div>
          </div>
        </div>
      </div>

      {documents.length === 0 ? (
        <div className="row justify-content-center">
          <div className="col-lg-6">
            <div className="card border-0 shadow-sm text-center">
              <div className="card-body py-5">
                <div className="bg-secondary bg-opacity-10 rounded-circle d-inline-flex align-items-center justify-content-center mb-4" style={{width: '80px', height: '80px'}}>
                  <FileText size={32} className="text-muted" />
                </div>
                <h4 className="  mb-3">No Documents Yet</h4>
                <p className="text-muted mb-4">Upload your first financial document to start analyzing with AI-powered intelligence.</p>
                <div className="row g-3 text-start">
                  <div className="col-md-6">
                    <div className="d-flex align-items-center">
                      <div className="bg-primary bg-opacity-10 rounded-2 p-2 me-3">
                        <FileText size={16} className="  " />
                      </div>
                      <small className="text-muted">Financial Reports</small>
                    </div>
                  </div>
                  <div className="col-md-6">
                    <div className="d-flex align-items-center">
                      <div className="bg-success bg-opacity-10 rounded-2 p-2 me-3">
                        <TrendingUp size={16} className="  cess" />
                      </div>
                      <small className="text-muted">Earnings Statements</small>
                    </div>
                  </div>
                  <div className="col-md-6">
                    <div className="d-flex align-items-center">
                      <div className="bg-warning bg-opacity-10 rounded-2 p-2 me-3">
                        <Layers size={16} className="text-warning" />
                      </div>
                      <small className="text-muted">Annual Reports</small>
                    </div>
                  </div>
                  <div className="col-md-6">
                    <div className="d-flex align-items-center">
                      <div className="bg-info bg-opacity-10 rounded-2 p-2 me-3">
                        <Hash size={16} className="text-info" />
                      </div>
                      <small className="text-muted">Balance Sheets</small>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      ) : (
        <div className="row g-4">
          {documents.map((doc, index) => (
            <div key={doc.fingerprint} className="col-lg-6 col-xl-4">
              <div className="card h-100 border-0 shadow-sm">
                <div className="card-body">
                  <div className="d-flex align-items-start mb-3">
                    <div className="bg-primary bg-opacity-10 rounded-3 p-3 me-3 flex-shrink-0">
                      <FileText size={24} className="  " />
                    </div>
                    <div className="flex-grow-1 min-w-0">
                      <h5 className="  mb-1 text-truncate">{doc.document_name}</h5>
                      <div className="d-flex align-items-center gap-3 small text-muted">
                        <span className="badge bg-success bg-opacity-20   cess">
                          {doc.document_type}
                        </span>
                        <span>{doc.total_chunks} chunks</span>
                      </div>
                    </div>
                  </div>

                  <div className="row g-3 mb-3">
                    <div className="col-6">
                      <div className="d-flex align-items-center">
                        <Calendar size={14} className="text-muted me-2" />
                        <small className="text-muted">
                          {new Date(doc.registration_date).toLocaleDateString()}
                        </small>
                      </div>
                    </div>
                    <div className="col-6">
                      <div className="d-flex align-items-center">
                        <Hash size={14} className="text-muted me-2" />
                        <small className="text-muted">
                          ID: {doc.fingerprint.substring(0, 8)}...
                        </small>
                      </div>
                    </div>
                  </div>

                  <div className="progress mb-3" style={{height: '6px'}}>
                    <div 
                      className="progress-bar bg-gradient" 
                      style={{width: '100%', background: 'linear-gradient(90deg, #198754, #20c997)'}}
                    ></div>
                  </div>

                  <div className="d-flex justify-content-between align-items-center">
                    <small className="  cess">
                      ✓ Processed & Indexed
                    </small>
                    <div className="badge bg-primary bg-opacity-20   ">
                      Document #{index + 1}
                    </div>
                  </div>
                </div>

                <div className="card-footer bg-transparent border-top border-secondary pt-3">
                  <div className="row g-2">
                    <div className="col">
                      <div className="text-center">
                        <Layers size={16} className="text-info mb-1" />
                        <div className="small text-muted">Chunks</div>
                        <div className="fw-bold  ">{doc.total_chunks}</div>
                      </div>
                    </div>
                    <div className="col">
                      <div className="text-center">
                        <TrendingUp size={16} className="  cess mb-1" />
                        <div className="small text-muted">Ready</div>
                        <div className="fw-bold   cess">✓</div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Documents Stats */}
      {documents.length > 0 && (
        <div className="row mt-5">
          <div className="col-12">
            <div className="card border-0 shadow-sm">
              <div className="card-body">
                <h6 className="  mb-3">📊 Repository Statistics</h6>
                <div className="row g-4">
                  <div className="col-md-3">
                    <div className="text-center">
                      <div className="bg-primary bg-opacity-10 rounded-3 p-3 mb-2 d-inline-block">
                        <FileText size={24} className="  " />
                      </div>
                      <h4 className="  mb-1">{documents.length}</h4>
                      <small className="text-muted">Total Documents</small>
                    </div>
                  </div>
                  <div className="col-md-3">
                    <div className="text-center">
                      <div className="bg-success bg-opacity-10 rounded-3 p-3 mb-2 d-inline-block">
                        <Layers size={24} className="  cess" />
                      </div>
                      <h4 className="  mb-1">{documents.reduce((acc, doc) => acc + doc.total_chunks, 0)}</h4>
                      <small className="text-muted">Total Chunks</small>
                    </div>
                  </div>
                  <div className="col-md-3">
                    <div className="text-center">
                      <div className="bg-info bg-opacity-10 rounded-3 p-3 mb-2 d-inline-block">
                        <Hash size={24} className="text-info" />
                      </div>
                      <h4 className="  mb-1">{Math.round(documents.reduce((acc, doc) => acc + doc.total_chunks, 0) / documents.length)}</h4>
                      <small className="text-muted">Avg Chunks/Doc</small>
                    </div>
                  </div>
                  <div className="col-md-3">
                    <div className="text-center">
                      <div className="bg-warning bg-opacity-10 rounded-3 p-3 mb-2 d-inline-block">
                        <TrendingUp size={24} className="text-warning" />
                      </div>
                      <h4 className="  cess mb-1">100%</h4>
                      <small className="text-muted">Processing Rate</small>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default DocumentsList;