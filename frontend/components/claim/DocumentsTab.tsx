import { TabComponentProps } from '@/types/claim';
import { Document, DocumentCategoryKey } from '@/types/document';
import { useDocuments } from '@/hooks/useDocuments';
import { useDocumentActions } from '@/hooks/useDocumentActions';
import { documentCategoryConfigs } from '@/lib/utils/documentCategories';
import DocumentUploadZone from '@/components/documents/DocumentUploadZone';
import DocumentCategory from '@/components/documents/DocumentCategory';
import LoadingState from '@/components/ui/LoadingState';

interface DocumentsTabProps extends TabComponentProps {
    uploadedFiles: File[];
    isUploading: boolean;
    handleFileUpload: (files: File[]) => Promise<void>;
    handleDrop: (e: React.DragEvent) => void;
    handleFileInput: (e: React.ChangeEvent<HTMLInputElement>) => void;
}

export default function DocumentsTab({
    claim,
    uploadedFiles,
    isUploading,
    handleDrop,
    handleFileInput
}: DocumentsTabProps) {
    const { documents, isLoading, setDocuments } = useDocuments(claim.case_id, uploadedFiles);
    const { viewDocument, deleteDocument, deletingDocumentId } = useDocumentActions();

    const handleDelete = async (doc: Document) => {
        const success = await deleteDocument(doc, (docId) => {
            setDocuments(prev => prev.filter(d => d.id !== docId));
        });
        if (success) {
            console.log('✅ Document deleted successfully:', doc.name);
        }
    };

    const groupDocumentsByCategory = (): Record<DocumentCategoryKey, Document[]> => {
        const categorized: Record<DocumentCategoryKey, Document[]> = {
            court_documents: [],
            contracts_policies: [],
            correspondence: [],
            general_documents: []
        };

        documents.forEach(doc => {
            const category = (doc.document_category || 'general_documents') as DocumentCategoryKey;
            if (categorized[category]) {
                categorized[category].push(doc);
            } else {
                categorized['general_documents'].push(doc);
            }
        });

        return categorized;
    };

    const categorizedDocs = groupDocumentsByCategory();

    return (
        <div>
            <div style={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                marginBottom: '1.5rem'
            }}>
                <h2 style={{
                    fontSize: '1.5rem',
                    fontWeight: '700',
                    color: '#1e293b',
                    margin: 0
                }}>
                    Documents
                </h2>
            </div>

            <DocumentUploadZone
                isUploading={isUploading}
                onDrop={handleDrop}
                onFileInput={handleFileInput}
            />

            <div>
                <h3 style={{
                    fontSize: '1.125rem',
                    fontWeight: '600',
                    color: '#374151',
                    margin: '0 0 1rem 0'
                }}>
                    All Documents ({documents.length})
                </h3>

                {isLoading ? (
                    <LoadingState />
                ) : documents.length > 0 ? (
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
                        {(Object.entries(categorizedDocs) as [DocumentCategoryKey, Document[]][]).map(([categoryKey, docs]) => (
                            <DocumentCategory
                                key={categoryKey}
                                config={documentCategoryConfigs[categoryKey]}
                                documents={docs}
                                onViewDocument={viewDocument}
                                onDeleteDocument={handleDelete}
                                deletingDocumentId={deletingDocumentId}
                            />
                        ))}
                    </div>
                ) : (
                    <p style={{
                        color: '#64748b',
                        fontStyle: 'italic',
                        backgroundColor: '#f8fafc',
                        padding: '2rem',
                        borderRadius: '0.5rem',
                        textAlign: 'center',
                        margin: 0
                    }}>
                        No documents have been uploaded yet.
                    </p>
                )}
            </div>
        </div>
    );
}