import { AlertCircle, Loader, CheckCircle, XCircle } from 'lucide-react';
import React from 'react';

export const LoadingSpinner = ({ size = 'sm', className = '' }) => (
  <div className={`spinner-border ${size === 'lg' ? 'spinner-border-lg' : ''}    ${className}`} role="status">
    <span className="visually-hidden">Loading...</span>
  </div>
);

export const ErrorAlert = ({ error, onDismiss }) => error && (
  <div className="alert alert-danger alert-dismissible border-0 shadow-sm" role="alert">
    <div className="d-flex align-items-center">
      <AlertCircle size={20} className="me-2 flex-shrink-0" />
      <div className="flex-grow-1">{error}</div>
      {onDismiss && (
        <button type="button" className="btn-close btn-close-white" onClick={onDismiss}></button>
      )}
    </div>
  </div>
);

export const SuccessAlert = ({ message, onDismiss }) => message && (
  <div className="alert alert-success alert-dismissible border-0 shadow-sm" role="alert">
    <div className="d-flex align-items-center">
      <CheckCircle size={20} className="me-2 flex-shrink-0" />
      <div className="flex-grow-1">{message}</div>
      {onDismiss && (
        <button type="button" className="btn-close" onClick={onDismiss}></button>
      )}
    </div>
  </div>
);
