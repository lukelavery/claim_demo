import { Document } from '@/types/document';
import { formatFileSize, isDocumentAnalyzed } from '@/lib/utils/documentCategories';

interface DocumentItemProps {
    document: Document;
    onView: (doc: Document) => void;
    onDelete: (doc: Document) => void;
    isDeleting: boolean;
}

export default function DocumentItem({ document, onView, onDelete, isDeleting }: DocumentItemProps) {
    const analyzed = isDocumentAnalyzed(document);

    const formatDate = (dateString: string) => {
        return new Date(dateString).toLocaleDateString('en-GB', {
            day: 'numeric',
            month: 'short',
            year: 'numeric'
        });
    };

    return (
        <div style={{
            backgroundColor: '#ffffff',
            border: '1px solid #e5e7eb',
            borderRadius: '0.5rem',
            padding: '1rem',
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            marginBottom: '0.5rem'
        }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                <span style={{ fontSize: '1.25rem' }}>📄</span>
                <div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '0.25rem' }}>
                        <p style={{
                            fontSize: '0.875rem',
                            fontWeight: '600',
                            color: '#1e293b',
                            margin: 0
                        }}>
                            {document.ai_suggested_name || document.name}
                        </p>
                        <span style={{
                            backgroundColor: '#f3f4f6',
                            color: '#374151',
                            fontSize: '0.8125rem',
                            fontWeight: '600',
                            padding: '0.125rem 0.5rem',
                            borderRadius: '0.25rem',
                            whiteSpace: 'nowrap'
                        }}>
                            📅 {document.ai_extracted_date ? formatDate(document.ai_extracted_date) : formatDate(document.created)}
                        </span>
                    </div>
                    <p style={{
                        fontSize: '0.75rem',
                        color: '#64748b',
                        margin: 0
                    }}>
                        {formatFileSize(document.size)}
                        {document.ai_confidence_score && (
                            <span style={{
                                marginLeft: '0.5rem',
                                color: document.ai_confidence_score > 0.7 ? '#10b981' : document.ai_confidence_score > 0.4 ? '#f59e0b' : '#ef4444'
                            }}>
                                • AI Analysis: {Math.round(document.ai_confidence_score * 100)}%
                            </span>
                        )}
                    </p>
                    {document.ai_summary && (
                        <p style={{
                            fontSize: '0.75rem',
                            color: '#6b7280',
                            margin: '0.25rem 0 0 0',
                            fontStyle: 'italic'
                        }}>
                            {document.ai_summary}
                        </p>
                    )}
                </div>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                <span style={{
                    color: analyzed ? '#10b981' : '#eab308',
                    fontSize: '0.875rem',
                    fontWeight: '600'
                }}>
                    {analyzed ? '✓ Processed' : '📁 Uploaded'}
                </span>
                <button
                    onClick={(e) => {
                        e.stopPropagation();
                        onView(document);
                    }}
                    style={{
                        backgroundColor: '#eff6ff',
                        color: '#2563eb',
                        border: '1px solid #bfdbfe',
                        padding: '0.25rem 0.5rem',
                        borderRadius: '0.375rem',
                        fontSize: '0.75rem',
                        fontWeight: '600',
                        cursor: 'pointer',
                        transition: 'all 0.2s',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '0.25rem'
                    }}
                    onMouseEnter={(e) => {
                        e.currentTarget.style.backgroundColor = '#dbeafe';
                        e.currentTarget.style.borderColor = '#93c5fd';
                    }}
                    onMouseLeave={(e) => {
                        e.currentTarget.style.backgroundColor = '#eff6ff';
                        e.currentTarget.style.borderColor = '#bfdbfe';
                    }}
                >
                    👁️ View
                </button>
                <button
                    onClick={(e) => {
                        e.stopPropagation();
                        onDelete(document);
                    }}
                    disabled={isDeleting}
                    style={{
                        backgroundColor: isDeleting ? '#f3f4f6' : '#fef2f2',
                        color: isDeleting ? '#9ca3af' : '#dc2626',
                        border: `1px solid ${isDeleting ? '#d1d5db' : '#fecaca'}`,
                        padding: '0.25rem 0.5rem',
                        borderRadius: '0.375rem',
                        fontSize: '0.75rem',
                        fontWeight: '600',
                        cursor: isDeleting ? 'not-allowed' : 'pointer',
                        transition: 'all 0.2s',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '0.25rem'
                    }}
                    onMouseEnter={(e) => {
                        if (!isDeleting) {
                            e.currentTarget.style.backgroundColor = '#fee2e2';
                            e.currentTarget.style.borderColor = '#fca5a5';
                        }
                    }}
                    onMouseLeave={(e) => {
                        if (!isDeleting) {
                            e.currentTarget.style.backgroundColor = '#fef2f2';
                            e.currentTarget.style.borderColor = '#fecaca';
                        }
                    }}
                >
                    {isDeleting ? '⏳' : '🗑️'}
                    {isDeleting ? 'Deleting...' : 'Delete'}
                </button>
            </div>
        </div>
    );
}
