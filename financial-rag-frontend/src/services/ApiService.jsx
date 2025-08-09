// src/services/ApiService.js
class ApiService {
  constructor() {
    this.baseURL = import.meta.env.VITE_APP_API_BASE_URL || 'http://localhost:8000';
  }

  async request(endpoint, options = {}) {
    try {
      const response = await fetch(`${this.baseURL}${endpoint}`, {
        headers: { 'Content-Type': 'application/json', ...options.headers },
        ...options,
      });

      if (!response.ok) {
        const error = await response.json().catch(() => ({}));
        throw new Error(error.error || `HTTP ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error(`API Error [${endpoint}]:`, error);
      throw error;
    }
  }

  // Health
  async getHealth() {
    return this.request('/health/');
  }

  // Documents
  async uploadDocument(file, documentName = null, forceReprocess = false) {
    const formData = new FormData();
    formData.append('file', file);
    if (documentName) formData.append('document_name', documentName);
    formData.append('force_reprocess', forceReprocess.toString());

    return fetch(`${this.baseURL}/documents/upload`, {
      method: 'POST',
      body: formData,
    }).then(res => res.json());
  }

  async getDocuments(documentType = null) {
    const params = documentType ? `?document_type=${documentType}` : '';
    return this.request(`/documents/${params}`);
  }

  // Sessions
  async createSession(sessionId = null) {
    return this.request('/sessions/', {
      method: 'POST',
      body: JSON.stringify({ session_id: sessionId }),
    });
  }

  async getSessionSummary(sessionId) {
    return this.request(`/sessions/${sessionId}/summary`);
  }

  // Queries
  async query(data) {
    return this.request('/queries/', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async crossDocumentQuery(data) {
    return this.request('/queries/cross-document', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async temporalTrendQuery(data) {
    return this.request('/queries/temporal-trend', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }
}

export const api = new ApiService();