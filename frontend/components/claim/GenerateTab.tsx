import { TabComponentProps } from '@/types/claim';
import DocumentCard from '@/components/ui/DocumentCard';
import { getPriorityDocuments, getFutureDocuments } from '@/lib/utils/documents';
import { useState } from 'react';
import { documentAPI } from '@/lib/api';

interface GenerateTabProps extends TabComponentProps {
    setShowGeneratingToast: (show: boolean) => void;
    setShowGeneratedToast: (show: boolean) => void;
    setGeneratingDocumentName: (name: string) => void;
}

export default function GenerateTab({
    claim,
    setShowGeneratingToast,
    setShowGeneratedToast,
    setGeneratingDocumentName
}: GenerateTabProps) {
    const priorityDocuments = getPriorityDocuments();
    const futureDocuments = getFutureDocuments();
    const [generatingDocument, setGeneratingDocument] = useState<string | null>(null);

    const handleDocumentGeneration = async (documentId: string) => {
        if (!claim?.id) {
            alert('No claim ID available');
            return;
        }

        setGeneratingDocument(documentId);

        // Get document name for toast
        let documentName = '';
        switch (documentId) {
            case 'response-form':
                documentName = 'ET3 Response Form';
                break;
            case 'grounds-resistance':
                documentName = 'Grounds of Resistance';
                break;
            case 'court-bundle':
                documentName = 'Court Bundle';
                break;
            default:
                documentName = 'Document';
        }

        // Show generating toast
        setGeneratingDocumentName(documentName);
        setShowGeneratingToast(true);

        try {
            let result;

            switch (documentId) {
                case 'response-form':
                    result = await documentAPI.generateResponseForm(claim.id);
                    break;
                case 'grounds-resistance':
                    result = await documentAPI.generateGroundsOfResistance(claim.id);
                    break;
                case 'court-bundle':
                    result = await documentAPI.generateCourtBundle(claim.id, claim.case_id);
                    break;
                default:
                    throw new Error(`Unknown document type: ${documentId}`);
            }

            if (result.status === 'demo_mode') {
                // Show demo information
                console.log('Demo mode result:', result);
                setShowGeneratingToast(false);
                alert(`Demo Mode: ${result.message}\n\nThis would generate a ${documentId} document for case ${result.claim_info.case_id}`);
            } else if (result.status === 'success') {
                // Show success with download option
                console.log('Generation successful:', result);

                // Hide generating toast and show success toast
                setShowGeneratingToast(false);
                setShowGeneratedToast(true);
                setTimeout(() => {
                    setShowGeneratedToast(false);
                }, 3000);

                // Auto-download if URL available
                if (result.download_url) {
                    window.open(result.download_url, '_blank');
                }
            } else {
                // Fallback for other response formats
                setShowGeneratingToast(false);
                alert(`Document generated: ${result.message || ''}`);
            }

        } catch (error) {
            console.error(`Error generating ${documentId}:`, error);
            setShowGeneratingToast(false);
            alert(`Failed to generate document: ${error instanceof Error ? error.message : 'Unknown error'}`);
        } finally {
            setGeneratingDocument(null);
        }
    };

    return (
        <div>
            <h2 style={{
                fontSize: '1.5rem',
                fontWeight: '700',
                color: '#1e293b',
                margin: '0 0 1.5rem 0'
            }}>
                Generate Documents
            </h2>

            <div style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))',
                gap: '1.5rem'
            }}>
                {/* Priority Documents */}
                {priorityDocuments.map((doc) => (
                    <DocumentCard
                        key={doc.id}
                        icon={doc.icon}
                        title={doc.title}
                        description={doc.description}
                        buttonText={doc.buttonText}
                        buttonColor={doc.buttonColor}
                        isDisabled={doc.isDisabled}
                        isLoading={generatingDocument === doc.id}
                        onClick={() => handleDocumentGeneration(doc.id)}
                    />
                ))}

                {/* Future Features Section */}
                <div style={{
                    gridColumn: '1 / -1',
                    borderTop: '1px solid #e2e8f0',
                    paddingTop: '2rem',
                    marginTop: '1rem'
                }}>
                    <h3 style={{
                        fontSize: '1.125rem',
                        fontWeight: '600',
                        color: '#64748b',
                        margin: '0 0 1.5rem 0',
                        textAlign: 'center'
                    }}>
                        Additional Features Coming Soon
                    </h3>

                    <div style={{
                        display: 'grid',
                        gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))',
                        gap: '1.5rem'
                    }}>
                        {/* Future Documents */}
                        {futureDocuments.map((doc) => (
                            <DocumentCard
                                key={doc.id}
                                icon={doc.icon}
                                title={doc.title}
                                description={doc.description}
                                buttonText={doc.buttonText}
                                buttonColor={doc.buttonColor}
                                isDisabled={doc.isDisabled}
                                onClick={() => handleDocumentGeneration(doc.id)}
                            />
                        ))}
                    </div>
                </div>
            </div>
        </div>
    );
}