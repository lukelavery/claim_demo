import { Document } from '@/types/document';
import { DocumentCategory as CategoryConfig } from '@/types/document';
import DocumentItem from './DocumentItem';
import { isDocumentAnalyzed } from '@/lib/utils/documentCategories';

interface DocumentCategoryProps {
    config: CategoryConfig;
    documents: Document[];
    onViewDocument: (doc: Document) => void;
    onDeleteDocument: (doc: Document) => void;
    deletingDocumentId: number | null;
}

export default function DocumentCategory({
    config,
    documents,
    onViewDocument,
    onDeleteDocument,
    deletingDocumentId
}: DocumentCategoryProps) {
    if (documents.length === 0) return null;

    // Sort documents: processed first, then by date
    const sortedDocuments = [...documents].sort((a, b) => {
        const aProcessed = isDocumentAnalyzed(a);
        const bProcessed = isDocumentAnalyzed(b);

        if (aProcessed && !bProcessed) return -1;
        if (!aProcessed && bProcessed) return 1;

        return new Date(b.created).getTime() - new Date(a.created).getTime();
    });

    return (
        <div style={{
            backgroundColor: config.backgroundColor,
            border: `1px solid ${config.borderColor}`,
            borderRadius: '0.75rem',
            padding: '1.5rem'
        }}>
            <div style={{
                display: 'flex',
                alignItems: 'center',
                gap: '0.75rem',
                marginBottom: '1rem'
            }}>
                <span style={{ fontSize: '1.5rem' }}>{config.icon}</span>
                <div>
                    <h4 style={{
                        fontSize: '1.125rem',
                        fontWeight: '700',
                        color: '#1e293b',
                        margin: 0
                    }}>
                        {config.title}
                    </h4>
                    <p style={{
                        fontSize: '0.875rem',
                        color: '#64748b',
                        margin: 0
                    }}>
                        {config.description} • {documents.length} document{documents.length !== 1 ? 's' : ''}
                    </p>
                </div>
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                {sortedDocuments.map(doc => (
                    <DocumentItem
                        key={doc.file_id}
                        document={doc}
                        onView={onViewDocument}
                        onDelete={onDeleteDocument}
                        isDeleting={deletingDocumentId === doc.id}
                    />
                ))}
            </div>
        </div>
    );
}
