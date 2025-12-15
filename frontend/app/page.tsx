'use client';

import { useState, useEffect } from 'react';
import ClaimsTable from '@/components/dashboard/ClaimsTable';
import CreateClaimModal from '@/components/dashboard/CreateClaimModal';
import DashboardHeader from '@/components/dashboard/DashboardHeader';
import SuccessNotification from '@/components/ui/SuccessNotification';
import { useClaims } from '@/hooks/useClaims';
import { useDocumentUpload } from '@/hooks/useDocumentUpload';
import { generateCaseId, calculateAverageSettlement, calculateSettlementRate } from '@/lib/utils/helpers';
import type { ExtractedClaimData } from '@/types/claim';

export default function Home() {
    const [showModal, setShowModal] = useState(false);
    const [showSuccessNotification, setShowSuccessNotification] = useState(false);
    const [currentCaseId, setCurrentCaseId] = useState<string>('');

    // Form state
    const [clientName, setClientName] = useState('');
    const [claimantName, setClaimantName] = useState('');
    const [caseType, setCaseType] = useState('');
    const [caseSummary, setCaseSummary] = useState('');
    const [settlementEstimate, setSettlementEstimate] = useState('');
    const [tribunalOffice, setTribunalOffice] = useState('');
    const [caseNumber, setCaseNumber] = useState('');
    const [dateReceived, setDateReceived] = useState('');
    const [aiConfidence, setAiConfidence] = useState('');

    // Use custom hooks
    const { claims, isLoading: isLoadingClaims } = useClaims();

    const {
        uploadedFiles,
        isProcessing,
        extractedData,
        errorMessage,
        uploadFiles,
        reset: resetUpload,
        setErrorMessage,
    } = useDocumentUpload({
        onSuccess: (data: ExtractedClaimData) => {
            // Populate form fields with extracted data
            setClientName(data.clientName);
            setClaimantName(data.claimantName);
            setCaseType(data.caseType);
            setCaseSummary(data.caseSummary);
            setSettlementEstimate(data.settlementEstimate);
            setTribunalOffice(data.tribunalOffice);
            setCaseNumber(data.caseNumber);
            setDateReceived(data.dateReceived);
            setAiConfidence(data.aiConfidence);
        },
        onError: () => {
            // Clear form fields on error
            setClientName('');
            setClaimantName('');
            setCaseType('');
            setCaseSummary('');
            setSettlementEstimate('');
            setTribunalOffice('');
            setCaseNumber('');
            setDateReceived('');
            setAiConfidence('');
        },
    });

    // Check for success notification flag after page load
    useEffect(() => {
        const claimCreated = sessionStorage.getItem('claimCreated');
        if (claimCreated === 'true') {
            sessionStorage.removeItem('claimCreated');
            setShowSuccessNotification(true);
            setTimeout(() => setShowSuccessNotification(false), 2500);
        }
    }, []);

    // Listen for the create claim modal event from ClaimsTable
    useEffect(() => {
        const handleOpenModal = () => setShowModal(true);
        window.addEventListener('openCreateClaimModal', handleOpenModal);
        return () => window.removeEventListener('openCreateClaimModal', handleOpenModal);
    }, []);

    const handleFileUpload = async (files: File[]) => {
        if (!files.length) return;

        // Generate a case ID if we don't have one yet
        const caseId = currentCaseId || generateCaseId();
        if (!currentCaseId) {
            setCurrentCaseId(caseId);
        }

        await uploadFiles(files, caseId);
    };

    const handleFileInput = (e: React.ChangeEvent<HTMLInputElement>) => {
        const files = Array.from(e.target.files || []);
        handleFileUpload(files);
    };

    const resetModal = () => {
        setShowModal(false);
        resetUpload();
        setClientName('');
        setClaimantName('');
        setCaseType('');
        setCaseSummary('');
        setSettlementEstimate('');
        setTribunalOffice('');
        setCaseNumber('');
        setDateReceived('');
        setAiConfidence('');
        setCurrentCaseId('');
    };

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
                    {/* Combined Card with Header and Table */}
                    <div style={{
                        backgroundColor: 'white',
                        borderRadius: '1rem',
                        boxShadow: '0 1px 3px 0 rgba(0, 0, 0, 0.1), 0 1px 2px 0 rgba(0, 0, 0, 0.06)',
                        border: '1px solid #e2e8f0',
                        overflow: 'hidden'
                    }}>
                        <DashboardHeader
                            claimsCount={claims.length}
                            averageSettlement={calculateAverageSettlement(claims)}
                            settlementRate={calculateSettlementRate(claims)}
                        />

                        {/* Divider */}
                        <div style={{
                            height: '1px',
                            backgroundColor: '#e2e8f0',
                            margin: '0 2rem'
                        }}></div>

                        {/* Claims Table */}
                        <div style={{
                            padding: '1.5rem 2rem'
                        }}>
                            <ClaimsTable claims={claims} isLoading={isLoadingClaims} />
                        </div>
                    </div>
                </div>
            </div>

            {/* Create Claim Modal */}
            <CreateClaimModal
                isOpen={showModal}
                onClose={resetModal}
                uploadedFiles={uploadedFiles}
                isProcessing={isProcessing}
                extractedData={extractedData}
                errorMessage={errorMessage}
                clientName={clientName}
                setClientName={setClientName}
                claimantName={claimantName}
                setClaimantName={setClaimantName}
                caseType={caseType}
                setCaseType={setCaseType}
                caseSummary={caseSummary}
                setCaseSummary={setCaseSummary}
                settlementEstimate={settlementEstimate}
                setSettlementEstimate={setSettlementEstimate}
                tribunalOffice={tribunalOffice}
                setTribunalOffice={setTribunalOffice}
                caseNumber={caseNumber}
                setCaseNumber={setCaseNumber}
                dateReceived={dateReceived}
                setDateReceived={setDateReceived}
                aiConfidence={aiConfidence}
                currentCaseId={currentCaseId}
                handleFileUpload={handleFileUpload}
                handleFileInput={handleFileInput}
                setErrorMessage={setErrorMessage}
                setShowSuccessNotification={setShowSuccessNotification}
            />

            <SuccessNotification
                message="Claim Created Successfully!"
                show={showSuccessNotification}
            />
        </>
    );
}