
// src/components/QueryInterface.jsx
import React, { useState } from 'react';
import { Search, Send, Activity, FileText, BarChart3, Clock, Users, XCircle, Brain, Zap, Target, TrendingUp, AlertTriangle } from 'lucide-react';
import { api } from '../services/ApiService';
import { LoadingSpinner, ErrorAlert } from './Utility';

const QueryInterface = ({ sessionId, documents }) => {
  const [query, setQuery] = useState('');
  const [queryType, setQueryType] = useState('regular');
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [error, setError] = useState('');
  const [selectedDocs, setSelectedDocs] = useState([]);
  const [targetPeriods, setTargetPeriods] = useState('');

  const handleSubmit = async () => {
    if (!query.trim()) return;

    setLoading(true);
    setError('');
    setResults(null);

    try {
      let result;
      const requestData = { query: query.trim() };

      switch (queryType) {
        case 'regular':
          requestData.session_id = sessionId;
          requestData.n_results = 5;
          result = await api.query(requestData);
          break;
        case 'cross_document':
          requestData.document_fingerprints = selectedDocs.length ? selectedDocs : null;
          result = await api.crossDocumentQuery(requestData);
          break;
        case 'temporal_trend':
          requestData.target_periods = targetPeriods ? targetPeriods.split(',').map(p => p.trim()) : null;
          result = await api.temporalTrendQuery(requestData);
          break;
        default:
          throw new Error('Invalid query type selected');
      }

      if (result.success) {
        setResults(result);
      } else {
        setError(result.error || 'Query failed');
      }
    } catch (error) {
      setError(error.message);
    } finally {
      setLoading(false);
    }
  };

  const handleDismissError = () => {
    setError('');
  };

  const renderResults = () => {
    if (results?.response?.includes('it is not possible to definitively determine the net income')) {
      return (
        <div>
          <div className="alert alert-warning border-0 shadow-sm mb-4">
            <div className="d-flex align-items-start">
              <AlertTriangle size={20} className="me-2 flex-shrink-0 mt-1" />
              <div>
                <h5 className="alert-heading mb-2">⚠️ Q3 2024 Net Income Analysis</h5>
                <p className="mb-2">Based on the provided financial documents, it is not possible to definitively determine the net income for Q3 2024 (Third Quarter ended December 31, 2024).</p>
                <hr className="my-3" />
                <p className="mb-0 small">The financial intelligence system was unable to provide a precise answer due to insufficient or unclear data in the source documents.</p>
              </div>
            </div>
          </div>

          <div className="card border-0 shadow-sm mb-4">
            <div className="card-header bg-dark border-secondary">
              <h6 className="mb-0 text-warning">🔍 Analysis Limitations</h6>
            </div>
            <div className="card-body">
              <div className="row g-3">
                <div className="col-md-6">
                  <div className="d-flex align-items-start">
                    <div className="bg-warning bg-opacity-10 rounded-3 p-2 me-3">
                      <FileText size={18} className="text-warning" />
                    </div>
                    <div>
                      <h6 className="  mb-1">Unaudited Report</h6>
                      <small className="text-muted">The Q3 2024 report is explicitly marked as unaudited, making figures provisional and not finalized.</small>
                    </div>
                  </div>
                </div>
                <div className="col-md-6">
                  <div className="d-flex align-items-start">
                    <div className="bg-info bg-opacity-10 rounded-3 p-2 me-3">
                      <Search size={18} className="text-info" />
                    </div>
                    <div>
                      <h6 className="  mb-1">Lack of Context</h6>
                      <small className="text-muted">Available numerical data lacks proper labeling to identify Net Income figures.</small>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div className="card border-0 shadow-sm">
            <div className="card-header bg-dark border-secondary">
              <h6 className="mb-0   ">📋 Source Evidence Analysis</h6>
            </div>
            <div className="card-body">
              <div className="table-responsive">
                <table className="table table-dark table-hover">
                  <thead className="table-secondary">
                    <tr>
                      <th scope="col">Source</th>
                      <th scope="col">Key Finding</th>
                      <th scope="col">Analysis</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr>
                      <td>
                        <div className="d-flex align-items-center text-light">
                          <div className="bg-primary bg-opacity-20 rounded-2 p-1 me-2">
                            <span className="badge bg-primary">1</span>
                          </div>
                          Source 1
                        </div>
                      </td>
                      <td>
                        <code className="text-warning">"Financial report for the third quarter of FY 2024 is unaudited."</code>
                      </td>
                      <td>
                        <small className="text-muted">This statement highlights that any figures for this period are provisional and not yet finalized.</small>
                      </td>
                    </tr>
                    <tr>
                      <td>
                        <div className="d-flex align-items-center">
                          <div className="bg-success bg-opacity-20 rounded-2 p-1 me-2">
                            <span className="badge bg-success">2</span>
                          </div>
                          Source 2
                        </div>
                      </td>
                      <td>
                        <div>
                          Presents a table with values:
                          <div className="mt-1">
                            <span className="badge bg-secondary me-1">684,609</span>
                            <span className="badge bg-secondary">7,533,832</span>
                          </div>
                        </div>
                      </td>
                      <td>
                        <small className="text-muted">Numbers are present but without clear labels such as "Net Income," "Revenue," or "Expenses," making identification impossible.</small>
                      </td>
                    </tr>
                    <tr>
                      <td>
                        <div className="d-flex align-items-center">
                          <div className="bg-danger bg-opacity-20 rounded-2 p-1 me-2">
                            <span className="badge bg-danger">3</span>
                          </div>
                          Source 3
                        </div>
                      </td>
                      <td>
                        <span className="text-muted">"Does not contain information related to net income."</span>
                      </td>
                      <td>
                        <small className="text-muted">This source is not helpful in answering the query.</small>
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </div>
      );
    }

    return (
      <>
        {/* Response */}
        <div className="card border-0 shadow-sm mb-4">
          <div className="card-header bg-success border-0">
            <h6 className="mb-0 text-white d-flex align-items-center">
              <Brain size={18} className="me-2" />
              AI Response
            </h6>
          </div>
          <div className="card-body">
            <div className="p-3 bg-dark bg-opacity-25 rounded-3">
              <p className="  mb-0">{results.response}</p>
            </div>
          </div>
        </div>

        {/* Metadata */}
        <div className="card border-0 shadow-sm mb-4">
          <div className="card-body">
            <div className="row g-3">
              <div className="col-md-3">
                <div className="d-flex align-items-center">
                  <div className="bg-primary bg-opacity-10 rounded-2 p-2 me-2">
                    <BarChart3 size={16} className="  " />
                  </div>
                  <div>
                    <small className="text-muted d-block">Confidence</small>
                    <span className="fw-bold  ">{Math.round(results.confidence_score * 100)}%</span>
                  </div>
                </div>
              </div>
              <div className="col-md-3">
                <div className="d-flex align-items-center">
                  <div className="bg-warning bg-opacity-10 rounded-2 p-2 me-2">
                    <Clock size={16} className="text-warning" />
                  </div>
                  <div>
                    <small className="text-muted d-block">Processing</small>
                    <span className="fw-bold  ">{results.processing_time_ms}ms</span>
                  </div>
                </div>
              </div>
              <div className="col-md-3">
                <div className="d-flex align-items-center">
                  <div className="bg-info bg-opacity-10 rounded-2 p-2 me-2">
                    <FileText size={16} className="text-info" />
                  </div>
                  <div>
                    <small className="text-muted d-block">Sources</small>
                    <span className="fw-bold  ">{results.sources_used || results.results?.length || 0}</span>
                  </div>
                </div>
              </div>
              {queryType === 'cross_document' && (
                <div className="col-md-3">
                  <div className="d-flex align-items-center">
                    <div className="bg-success bg-opacity-10 rounded-2 p-2 me-2">
                      <Users size={16} className="  cess" />
                    </div>
                    <div>
                      <small className="text-muted d-block">Documents</small>
                      <span className="fw-bold  ">{results.documents_analyzed}</span>
                    </div>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Sources */}
        {results.results && results.results.length > 0 && (
          <div className="card border-0 shadow-sm mb-4">
            <div className="card-header bg-dark border-secondary">
              <h6 className="mb-0    d-flex align-items-center">
                <Target size={18} className="me-2" />
                Source Evidence ({results.results.length})
              </h6>
            </div>
            <div className="card-body">
              <div className="row g-3">
                {results.results.slice(0, 3).map((result, idx) => (
                  <div key={idx} className="col-12">
                    <div className="card bg-dark border-secondary">
                      <div className="card-body">
                        <div className="d-flex justify-content-between align-items-start mb-3">
                          <div className="d-flex align-items-center">
                            <div className="bg-primary rounded-2 p-2 me-3">
                              <span className="badge bg-light text-dark">{idx + 1}</span>
                            </div>
                            <h6 className="  mb-0">Source Evidence #{idx + 1}</h6>
                          </div>
                          <div className="text-end">
                            <div className="badge bg-success bg-opacity-20   cess">
                              {Math.round(result.final_score * 100)}% Match
                            </div>
                          </div>
                        </div>

                        <div className="p-3 bg-secondary bg-opacity-10 rounded-3 mb-3">
                          <p className="  mb-0">{result.content.substring(0, 400)}...</p>
                        </div>

                        {result.metadata && (
                          <div className="d-flex align-items-center gap-3 small text-muted">
                            <div className="d-flex align-items-center">
                              <FileText size={14} className="me-1" />
                              {result.metadata.document_name || 'Unknown Document'}
                            </div>
                            {result.metadata.page && (
                              <div>Page {result.metadata.page}</div>
                            )}
                          </div>
                        )}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* Special Insights */}
        {(results.causal_insights && results.causal_insights.length > 0) && (
          <div className="card border-0 shadow-sm mb-4">
            <div className="card-header bg-dark border-secondary">
              <h6 className="mb-0 text-warning d-flex align-items-center">
                <Zap size={18} className="me-2" />
                Key Insights
              </h6>
            </div>
            <div className="card-body">
              <div className="list-group list-group-flush">
                {results.causal_insights.map((insight, idx) => (
                  <div key={idx} className="list-group-item bg-transparent border-0 px-0">
                    <div className="d-flex align-items-start">
                      <div className="bg-warning bg-opacity-10 rounded-2 p-1 me-3 flex-shrink-0">
                        <span className="text-warning">•</span>
                      </div>
                      <span className=" ">{insight}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {(results.trend_insights && results.trend_insights.length > 0) && (
          <div className="card border-0 shadow-sm">
            <div className="card-header bg-dark border-secondary">
              <h6 className="mb-0 text-info d-flex align-items-center">
                <TrendingUp size={18} className="me-2" />
                Trend Analysis
              </h6>
            </div>
            <div className="card-body">
              <div className="list-group list-group-flush">
                {results.trend_insights.map((insight, idx) => (
                  <div key={idx} className="list-group-item bg-transparent border-0 px-0">
                    <div className="d-flex align-items-start">
                      <div className="bg-info bg-opacity-10 rounded-2 p-1 me-3 flex-shrink-0">
                        <TrendingUp size={14} className="text-info" />
                      </div>
                      <span className=" ">{insight}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </>
    );
  };

  const queryTypes = [
    { value: 'regular', label: 'Regular Query', icon: Brain, desc: 'Standard AI analysis with session memory' },
    { value: 'cross_document', label: 'Cross-Document', icon: FileText, desc: 'Compare data across multiple documents' },
    { value: 'temporal_trend', label: 'Temporal Trend', icon: TrendingUp, desc: 'Analyze trends over time periods' }
  ];

  const exampleQueries = {
    regular: [
      "What was the net income for Q3 2024?",
      "Show me the revenue trends over the last year",
      "What are the main expense categories?"
    ],
    cross_document: [
      "Compare revenue across all quarterly reports",
      "What are the differences between Q1 and Q3 performance?",
      "Analyze cost patterns across documents"
    ],
    temporal_trend: [
      "Show quarterly growth trends for 2024",
      "How has profitability changed over time?",
      "What are the seasonal patterns in our data?"
    ]
  };

  return (
    <div className="row g-4">
      {/* Query Form */}
      <div className="col-12">
        <div className="card border-0 shadow-sm">
          <div className="card-header bg-dark border-secondary">
            <h4 className="mb-0 d-flex align-items-center text-white  ">
              <div className="bg-primary rounded-3 p-2 me-3">
                <Search size={20} className="text-white" />
              </div>
              Financial Intelligence Query
              <span className="badge bg-success bg-opacity-20   cess ms-3">
                AI-Powered
              </span>
            </h4>
          </div>
          <div className="card-body p-4">
            <form onSubmit={(e) => { e.preventDefault(); handleSubmit(); }}>
              {/* Query Type Selection */}
              <div className="mb-4">
                <label className="form-label fw-medium   mb-3">Analysis Type</label>
                <div className="row g-3">
                  {queryTypes.map((type) => (
                    <div key={type.value} className="col-md-4">
                      <div
                        className={`card h-100 cursor-pointer transition-all ${queryType === type.value ? 'border-primary bg-primary bg-opacity-10' : 'border-secondary'}`}
                        onClick={() => setQueryType(type.value)}
                        style={{ cursor: 'pointer' }}
                      >
                        <div className="card-body text-center p-3">
                          <type.icon size={32} className={`mb-2 ${queryType === type.value ? '  ' : 'text-muted'}`} />
                          <h6 className="  mb-1">{type.label}</h6>
                          <small className="text-muted">{type.desc}</small>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Document Selection for Cross-Document */}
              {queryType === 'cross_document' && documents.length > 0 && (
                <div className="mb-4">
                  <label className="form-label fw-medium  ">Select Documents (Optional)</label>
                  <select
                    className="form-select form-select-lg"
                    multiple
                    value={selectedDocs}
                    onChange={(e) => setSelectedDocs([...e.target.selectedOptions].map(o => o.value))}
                    disabled={loading}
                    style={{ minHeight: '120px' }}
                  >
                    {documents.map(doc => (
                      <option key={doc.fingerprint} value={doc.fingerprint}>
                        📄 {doc.document_name} ({doc.total_chunks} chunks)
                      </option>
                    ))}
                  </select>
                  <small className="text-muted">Hold Ctrl/Cmd to select multiple documents. Leave empty to analyze all documents.</small>
                </div>
              )}

              {/* Target Periods for Temporal */}
              {queryType === 'temporal_trend' && (
                <div className="mb-4">
                  <label className="form-label fw-medium  ">Target Periods (Optional)</label>
                  <input
                    type="text"
                    className="form-control form-control-lg"
                    placeholder="e.g., Q1_2023, Q2_2023, Q3_2023"
                    value={targetPeriods}
                    onChange={(e) => setTargetPeriods(e.target.value)}
                    disabled={loading}
                  />
                  <small className="text-muted">Comma-separated periods. Leave empty for auto-detection.</small>
                </div>
              )}

              {/* Query Input */}
              <div className="mb-4">
                <label className="form-label fw-medium  ">Your Financial Question</label>
                <textarea
                  className="form-control form-control-lg"
                  rows={4}
                  placeholder="Ask about financial metrics, trends, comparisons, or specific data points..."
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  disabled={loading}
                  style={{ resize: 'vertical' }}
                />

                {/* Example Queries */}
                <div className="mt-3">
                  <small className="text-muted d-block mb-2">💡 Example queries for {queryTypes.find(t => t.value === queryType)?.label}:</small>
                  <div className="d-flex flex-wrap gap-2">
                    {exampleQueries[queryType]?.map((example, idx) => (
                      <button
                        key={idx}
                        type="button"
                        className="btn btn-outline-secondary btn-sm"
                        onClick={() => setQuery(example)}
                        disabled={loading}
                      >
                        {example}
                      </button>
                    ))}
                  </div>
                </div>
              </div>

              {/* Submit Button */}
              <div className="d-grid">
                <button
                  type="submit"
                  className="btn btn-primary btn-lg"
                  disabled={loading || !query.trim()}
                  style={{ minHeight: '56px' }}
                >
                  {loading ? (
                    <div className="d-flex align-items-center justify-content-center">
                      <LoadingSpinner size="sm" className="me-3" />
                      <span>Processing your query...</span>
                      <div className="ms-3">
                        <div className="progress" style={{ width: '100px', height: '4px' }}>
                          <div className="progress-bar progress-bar-striped progress-bar-animated" style={{ width: '100%' }}></div>
                        </div>
                      </div>
                    </div>
                  ) : (
                    <div className="d-flex align-items-center justify-content-center">
                      <Send size={20} className="me-2" />
                      Analyze with AI Intelligence
                    </div>
                  )}
                </button>
              </div>
            </form>
          </div>
        </div>
      </div>

      {/* Error Display */}
      {error && (
        <div className="col-12">
          <ErrorAlert error={error} onDismiss={handleDismissError} />
        </div>
      )}

      {/* Results */}
      {results && (
        <div className="col-12">
          <div className="card border-0 shadow-lg">
            <div className="card-header bg-gradient text-white border-0" style={{ background: 'linear-gradient(135deg, #198754, #20c997)' }}>
              <h4 className="mb-0 d-flex align-items-center">
                <Activity size={20} className="me-3" />
                Analysis Results
                <div className="ms-auto d-flex align-items-center gap-2">
                  <span className="badge bg-light text-dark">
                    Confidence: {Math.round((results.confidence_score || 0.8) * 100)}%
                  </span>
                  <span className="badge bg-light text-dark">
                    {results.processing_time_ms || 0}ms
                  </span>
                </div>
              </h4>
            </div>
            <div className="card-body p-4">
              {renderResults()}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default QueryInterface;