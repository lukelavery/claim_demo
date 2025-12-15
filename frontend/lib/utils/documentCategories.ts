import { DocumentCategory, DocumentCategoryKey } from '@/types/document';

export const documentCategoryConfigs: Record<DocumentCategoryKey, DocumentCategory> = {
    court_documents: {
        title: 'Court Documents',
        icon: '⚖️',
        description: 'Legal documents, witness statements, tribunal forms',
        backgroundColor: '#fef3f2',
        borderColor: '#fecaca',
        accentColor: '#ef4444'
    },
    contracts_policies: {
        title: 'Contracts & Policies',
        icon: '📋',
        description: 'Employment contracts, company policies, handbooks',
        backgroundColor: '#f0f9ff',
        borderColor: '#bae6fd',
        accentColor: '#0ea5e9'
    },
    correspondence: {
        title: 'Correspondence',
        icon: '📧',
        description: 'Emails, letters, internal communications',
        backgroundColor: '#f0fdf4',
        borderColor: '#bbf7d0',
        accentColor: '#22c55e'
    },
    general_documents: {
        title: 'General Documents',
        icon: '📄',
        description: 'Meeting notes, reports, miscellaneous files',
        backgroundColor: '#fefce8',
        borderColor: '#fde047',
        accentColor: '#eab308'
    }
};

export const isDocumentAnalyzed = (doc: { ai_processed_at?: string; ai_suggested_name?: string; ai_summary?: string }) => {
    return !!(doc.ai_processed_at || doc.ai_suggested_name || doc.ai_summary);
};

export const formatFileSize = (bytes: number): string => {
    return (bytes / 1024 / 1024).toFixed(2) + ' MB';
};
