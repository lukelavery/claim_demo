'use client';

import { useState } from 'react';
import { ClaimDetails } from '@/types/claim';
import DetailsTab from '../../../components/claim/DetailsTab';
import DocumentsTab from '../../../components/claim/DocumentsTab';
import ChronologyTab from '../../../components/claim/ChronologyTab';
import GenerateTab from '../../../components/claim/GenerateTab';
import ClaimHeader from '@/components/claim/ClaimHeader';
import TabNavigation from '@/components/claim/TabNavigation';
import ToastNotification from '@/components/ui/ToastNotification';
import LoadingState from '@/components/ui/LoadingState';
import ErrorState from '@/components/ui/ErrorState';
import { useClaim } from '@/hooks/useClaim';
import { useFileUpload } from '@/hooks/useFileUpload';
import { useClaimActions } from '@/hooks/useClaimActions';
import { formatDate, formatCaseType } from '@/lib/utils/formatters';

export default function ClaimPage({ params }: { params: { id: string } }) {
    const [activeTab, setActiveTab] = useState('details');
    const [showUploadingToast, setShowUploadingToast] = useState(false);
    const [showSuccessToast, setShowSuccessToast] = useState(false);
    const [showGeneratingToast, setShowGeneratingToast] = useState(false);
    const [showGeneratedToast, setShowGeneratedToast] = useState(false);
    const [generatingDocumentName, setGeneratingDocumentName] = useState('');

    const { claim, isLoading, setClaim } = useClaim(params.id);

    const {
        uploadedFiles,
        isUploading,
        uploadingFileCount,
        uploadFiles,
        handleFileInput,
        handleDrop,
    } = useFileUpload({
        caseId: claim?.case_id || '',
        onUploadStart: () => {
            setShowUploadingToast(true);
        },
        onSuccess: async () => {
            // Refresh claim data to get updated document count
            const response = await fetch(`http://localhost:8000/api/claims/${params.id}`);
            if (response.ok) {
                const updatedClaim = await response.json();
                setClaim(updatedClaim);
            }
            // Show success notification
            setShowUploadingToast(false);
            setShowSuccessToast(true);
            setTimeout(() => setShowSuccessToast(false), 3000);
        },
        onError: (error) => {
            setShowUploadingToast(false);
            alert(`Upload failed: ${error}`);
        }
    });

    const { deleteClaim } = useClaimActions(
        claim?.id || 0,
        claim?.client_name || ''
    );

    if (isLoading) {
        return <LoadingState />;
    }

    if (!claim) {
        return <ErrorState />;
    }

    return (
        <>
            <div style={{
                minHeight: '100vh',
                backgroundColor: '#f8fafc',
                fontFamily: 'system-ui, -apple-system, sans-serif'
            }}>
                <div style={{
                    maxWidth: '1200px',
                    margin: '0 auto',
                    padding: '2rem'
                }}>
                    <ClaimHeader claim={claim} onDelete={deleteClaim} />

                    <TabNavigation
                        activeTab={activeTab}
                        onTabChange={setActiveTab}
                    />

                    {/* Tab Content */}
                    <div style={{
                        backgroundColor: 'white',
                        borderRadius: '1rem',
                        boxShadow: '0 1px 3px 0 rgba(0, 0, 0, 0.1)',
                        border: '1px solid #e2e8f0',
                        padding: '2rem'
                    }}>
                        {activeTab === 'details' && (
                            <DetailsTab
                                claim={claim}
                                formatDate={formatDate}
                                formatCaseType={formatCaseType}
                            />
                        )}

                        {activeTab === 'documents' && (
                            <DocumentsTab
                                claim={claim}
                                formatDate={formatDate}
                                formatCaseType={formatCaseType}
                                uploadedFiles={uploadedFiles}
                                isUploading={isUploading}
                                handleFileUpload={uploadFiles}
                                handleDrop={handleDrop}
                                handleFileInput={handleFileInput}
                            />
                        )}

                        {activeTab === 'chronology' && (
                            <ChronologyTab
                                claim={claim}
                                formatDate={formatDate}
                                formatCaseType={formatCaseType}
                            />
                        )}

                        {activeTab === 'generate' && (
                            <GenerateTab
                                claim={claim}
                                formatDate={formatDate}
                                formatCaseType={formatCaseType}
                                setShowGeneratingToast={setShowGeneratingToast}
                                setShowGeneratedToast={setShowGeneratedToast}
                                setGeneratingDocumentName={setGeneratingDocumentName}
                            />
                        )}
                    </div>
                </div>
            </div>

            <ToastNotification
                show={showUploadingToast}
                type="uploading"
                title={`Uploading ${uploadingFileCount} ${uploadingFileCount === 1 ? 'document' : 'documents'}...`}
                message="Please wait while we process your files"
            />

            <ToastNotification
                show={showSuccessToast}
                type="success"
                title={`${uploadingFileCount === 1 ? 'Document' : 'Documents'} Uploaded Successfully!`}
                message={`${uploadingFileCount} ${uploadingFileCount === 1 ? 'file has' : 'files have'} been added to the case`}
            />

            <ToastNotification
                show={showGeneratingToast}
                type="generating"
                title={`Generating ${generatingDocumentName}...`}
                message="This may take a few moments"
            />

            <ToastNotification
                show={showGeneratedToast}
                type="generated"
                title={`${generatingDocumentName} Generated!`}
                message="Opening in new tab..."
            />

            <style jsx>{`
                @keyframes spin {
                    0% { transform: rotate(0deg); }
                    100% { transform: rotate(360deg); }
                }
                
                @keyframes slideDown {
                    0% {
                        opacity: 0;
                        transform: translateX(-50%) translateY(-2rem);
                    }
                    100% {
                        opacity: 1;
                        transform: translateX(-50%) translateY(0);
                    }
                }
            `}</style>
        </>
    );
}