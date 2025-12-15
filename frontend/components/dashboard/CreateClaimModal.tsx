'use client';

interface CreateClaimModalProps {
    isOpen: boolean;
    onClose: () => void;
    uploadedFiles: File[];
    isProcessing: boolean;
    extractedData: any;
    errorMessage: string;
    clientName: string;
    setClientName: (value: string) => void;
    claimantName: string;
    setClaimantName: (value: string) => void;
    caseType: string;
    setCaseType: (value: string) => void;
    caseSummary: string;
    setCaseSummary: (value: string) => void;
    settlementEstimate: string;
    setSettlementEstimate: (value: string) => void;
    tribunalOffice: string;
    setTribunalOffice: (value: string) => void;
    caseNumber: string;
    setCaseNumber: (value: string) => void;
    dateReceived: string;
    setDateReceived: (value: string) => void;
    aiConfidence: string;
    currentCaseId: string;
    handleFileUpload: (files: File[]) => void;
    handleFileInput: (e: React.ChangeEvent<HTMLInputElement>) => void;
    setErrorMessage: (message: string) => void;
    setShowSuccessNotification: (show: boolean) => void;
}

export default function CreateClaimModal({
    isOpen,
    onClose,
    uploadedFiles,
    isProcessing,
    extractedData,
    errorMessage,
    clientName,
    setClientName,
    claimantName,
    setClaimantName,
    caseType,
    setCaseType,
    caseSummary,
    setCaseSummary,
    settlementEstimate,
    setSettlementEstimate,
    tribunalOffice,
    setTribunalOffice,
    caseNumber,
    setCaseNumber,
    dateReceived,
    setDateReceived,
    aiConfidence,
    currentCaseId,
    handleFileUpload,
    handleFileInput,
    setErrorMessage,
    setShowSuccessNotification
}: CreateClaimModalProps) {
    if (!isOpen) return null;

    const handleCreateClaim = async () => {
        if (extractedData && uploadedFiles.length > 0) {
            const claimData = {
                case_id: currentCaseId,
                client_name: clientName,
                claimant_name: claimantName,
                case_type: caseType,
                case_summary: caseSummary,
                settlement_estimate: settlementEstimate,
                tribunal_office: tribunalOffice,
                case_number: caseNumber,
                date_received: dateReceived,
                ai_confidence: parseFloat(aiConfidence.replace('%', '')) / 100,
                ai_confidence_display: aiConfidence,
                documents_count: uploadedFiles.length,
                documents_analyzed: uploadedFiles.map(f => f.name),
                status: "Case Submitted",
                key_facts: extractedData.keyFacts || [],
                relevant_laws: extractedData.relevantLaws || []
            };

            console.log('Creating claim with data:', claimData);

            try {
                const response = await fetch('http://localhost:8000/api/claims/', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify(claimData),
                });

                if (!response.ok) {
                    const errorData = await response.json();
                    throw new Error(errorData.detail || 'Failed to create claim');
                }

                const createdClaim = await response.json();
                console.log('✅ Claim created successfully:', createdClaim);

                // Close modal first
                onClose();

                // Set flag in sessionStorage before refresh
                sessionStorage.setItem('claimCreated', 'true');

                // Refresh immediately to show new claim
                window.location.reload();
            } catch (error) {
                console.error('Failed to create claim:', error);
                setErrorMessage(`Failed to create claim: ${error instanceof Error ? error.message : 'Unknown error'}`);
            }
        }
    };

    return (
        <>
            <div
                style={{
                    position: 'fixed',
                    top: 0,
                    left: 0,
                    right: 0,
                    bottom: 0,
                    backgroundColor: 'rgba(0, 0, 0, 0.5)',
                    zIndex: 1000,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    padding: '2rem'
                }}
                onClick={(e) => {
                    if (e.target === e.currentTarget) {
                        onClose();
                    }
                }}
            >
                <div style={{
                    backgroundColor: 'white',
                    borderRadius: '1rem',
                    width: '100%',
                    maxWidth: '900px',
                    maxHeight: '90vh',
                    overflow: 'auto',
                    boxShadow: '0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04)'
                }}>
                    {/* Modal Header */}
                    <div style={{
                        padding: '1.5rem',
                        borderBottom: '1px solid #e2e8f0',
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center'
                    }}>
                        <div>
                            <h2 style={{
                                fontSize: '1.25rem',
                                fontWeight: '600',
                                color: '#1e293b',
                                margin: 0
                            }}>
                                Create New Claim
                            </h2>
                            <p style={{
                                color: '#64748b',
                                margin: '0.25rem 0 0 0',
                                fontSize: '0.875rem'
                            }}>
                                Upload documents and let AI extract claim information
                            </p>
                        </div>
                        <button
                            onClick={onClose}
                            style={{
                                backgroundColor: 'transparent',
                                border: 'none',
                                fontSize: '1.5rem',
                                cursor: 'pointer',
                                color: '#64748b',
                                padding: '0.5rem'
                            }}
                        >
                            ×
                        </button>
                    </div>

                    {/* Modal Content */}
                    <div style={{ padding: '1.5rem' }}>
                        {/* Error Message Display in Modal */}
                        {errorMessage && (
                            <div style={{
                                backgroundColor: '#fef2f2',
                                border: '1px solid #fecaca',
                                color: '#dc2626',
                                padding: '1rem',
                                borderRadius: '0.5rem',
                                marginBottom: '1.5rem'
                            }}>
                                <strong>Error:</strong> {errorMessage}
                            </div>
                        )}

                        {/* Document Upload Section */}
                        <div style={{ marginBottom: '2rem' }}>
                            <h3 style={{
                                fontSize: '1rem',
                                fontWeight: '600',
                                color: '#1e293b',
                                margin: '0 0 1rem 0'
                            }}>
                                Upload Documents
                            </h3>

                            <div
                                style={{
                                    border: '2px dashed #d1d5db',
                                    borderRadius: '0.75rem',
                                    padding: '3rem 2rem',
                                    textAlign: 'center',
                                    backgroundColor: '#f9fafb',
                                    cursor: 'pointer'
                                }}
                                onDragOver={(e) => {
                                    e.preventDefault();
                                    e.currentTarget.style.borderColor = '#7c3aed';
                                    e.currentTarget.style.backgroundColor = '#faf5ff';
                                }}
                                onDragLeave={(e) => {
                                    e.currentTarget.style.borderColor = '#d1d5db';
                                    e.currentTarget.style.backgroundColor = '#f9fafb';
                                }}
                                onDrop={(e) => {
                                    e.preventDefault();
                                    e.currentTarget.style.borderColor = '#d1d5db';
                                    e.currentTarget.style.backgroundColor = '#f9fafb';
                                    const files = Array.from(e.dataTransfer.files);
                                    handleFileUpload(files);
                                }}
                                onClick={() => {
                                    const input = document.getElementById('fileInput') as HTMLInputElement;
                                    if (input) input.click();
                                }}
                            >
                                <div style={{
                                    fontSize: '3rem',
                                    marginBottom: '1rem',
                                    color: '#9ca3af'
                                }}>
                                    📄
                                </div>
                                <p style={{
                                    fontSize: '1.125rem',
                                    fontWeight: '600',
                                    color: '#374151',
                                    margin: '0 0 0.5rem 0'
                                }}>
                                    Drop documents here or click to browse
                                </p>
                                <p style={{
                                    fontSize: '0.875rem',
                                    color: '#6b7280',
                                    margin: 0
                                }}>
                                    Supports PDF, DOC, DOCX, TXT files up to 10MB<br />
                                    <strong>Files upload immediately to Firebase when dropped</strong>
                                </p>
                                <input
                                    id="fileInput"
                                    type="file"
                                    multiple
                                    accept=".pdf,.doc,.docx,.txt"
                                    style={{ display: 'none' }}
                                    onChange={handleFileInput}
                                />
                            </div>

                            {/* File List */}
                            {uploadedFiles.length > 0 && (
                                <div style={{ marginTop: '1rem' }}>
                                    {uploadedFiles.map((file, index) => (
                                        <div key={index} style={{
                                            display: 'flex',
                                            justifyContent: 'space-between',
                                            alignItems: 'center',
                                            padding: '0.75rem',
                                            backgroundColor: '#f0fdf4',
                                            border: '1px solid #bbf7d0',
                                            borderRadius: '0.5rem',
                                            marginBottom: '0.5rem'
                                        }}>
                                            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                                                <span style={{ fontSize: '1.25rem' }}>📄</span>
                                                <div>
                                                    <p style={{ fontSize: '0.875rem', fontWeight: '600', color: '#1e293b', margin: 0 }}>
                                                        {file.name}
                                                    </p>
                                                    <p style={{ fontSize: '0.75rem', color: '#64748b', margin: 0 }}>
                                                        {(file.size / 1024 / 1024).toFixed(2)} MB • Uploaded to Firebase
                                                    </p>
                                                </div>
                                            </div>
                                            <span style={{ color: '#10b981', fontSize: '0.875rem', fontWeight: '600' }}>
                                                ✓ Uploaded
                                            </span>
                                        </div>
                                    ))}
                                </div>
                            )}
                        </div>

                        {/* AI Processing Status */}
                        {isProcessing && (
                            <div style={{ marginBottom: '2rem' }}>
                                <div style={{
                                    backgroundColor: '#f0f9ff',
                                    border: '1px solid #7dd3fc',
                                    borderRadius: '0.75rem',
                                    padding: '1rem',
                                    display: 'flex',
                                    alignItems: 'center',
                                    gap: '0.75rem'
                                }}>
                                    <div style={{
                                        width: '1.5rem',
                                        height: '1.5rem',
                                        border: '2px solid #7dd3fc',
                                        borderTop: '2px solid #0369a1',
                                        borderRadius: '50%',
                                        animation: 'spin 1s linear infinite'
                                    }}></div>
                                    <div>
                                        <p style={{
                                            fontWeight: '600',
                                            color: '#0369a1',
                                            margin: '0 0 0.25rem 0'
                                        }}>
                                            AI Processing Documents...
                                        </p>
                                        <p style={{
                                            fontSize: '0.875rem',
                                            color: '#075985',
                                            margin: 0
                                        }}>
                                            Documents uploaded to Firebase! Now analyzing and extracting case information...
                                        </p>
                                    </div>
                                </div>
                            </div>
                        )}

                        {/* Extracted Information */}
                        {extractedData && (
                            <div>
                                <h3 style={{
                                    fontSize: '1rem',
                                    fontWeight: '600',
                                    color: '#1e293b',
                                    margin: '0 0 1rem 0'
                                }}>
                                    AI Extracted Information
                                </h3>

                                <div style={{
                                    display: 'grid',
                                    gridTemplateColumns: '1fr 1fr',
                                    gap: '1rem'
                                }}>
                                    <div>
                                        <label style={{
                                            display: 'block',
                                            fontSize: '0.875rem',
                                            fontWeight: '600',
                                            color: '#374151',
                                            marginBottom: '0.5rem'
                                        }}>
                                            Respondent
                                        </label>
                                        <input
                                            type="text"
                                            value={clientName}
                                            onChange={(e) => setClientName(e.target.value)}
                                            style={{
                                                width: '100%',
                                                padding: '0.75rem',
                                                border: '1px solid #d1d5db',
                                                borderRadius: '0.5rem',
                                                fontSize: '0.875rem',
                                                boxSizing: 'border-box'
                                            }}
                                            placeholder="AI will extract from documents"
                                        />
                                    </div>

                                    <div>
                                        <label style={{
                                            display: 'block',
                                            fontSize: '0.875rem',
                                            fontWeight: '600',
                                            color: '#374151',
                                            marginBottom: '0.5rem'
                                        }}>
                                            Claimant
                                        </label>
                                        <input
                                            type="text"
                                            value={claimantName}
                                            onChange={(e) => setClaimantName(e.target.value)}
                                            style={{
                                                width: '100%',
                                                padding: '0.75rem',
                                                border: '1px solid #d1d5db',
                                                borderRadius: '0.5rem',
                                                fontSize: '0.875rem',
                                                boxSizing: 'border-box'
                                            }}
                                            placeholder="AI will extract from documents"
                                        />
                                    </div>

                                    <div style={{ gridColumn: '1 / -1' }}>
                                        <label style={{
                                            display: 'block',
                                            fontSize: '0.875rem',
                                            fontWeight: '600',
                                            color: '#374151',
                                            marginBottom: '0.5rem'
                                        }}>
                                            Case Type
                                        </label>
                                        <select
                                            value={caseType}
                                            onChange={(e) => {
                                                console.log('🔄 Case type changed to:', e.target.value);
                                                setCaseType(e.target.value);
                                            }}
                                            style={{
                                                width: '100%',
                                                padding: '0.75rem',
                                                border: '1px solid #d1d5db',
                                                borderRadius: '0.5rem',
                                                fontSize: '0.875rem',
                                                boxSizing: 'border-box'
                                            }}
                                        >
                                            <option value="">AI will suggest...</option>
                                            <option value="unfair-dismissal">Unfair Dismissal</option>
                                            <option value="discrimination-race">Discrimination (Race)</option>
                                            <option value="discrimination-sex">Discrimination (Sex)</option>
                                            <option value="discrimination-age">Discrimination (Age)</option>
                                            <option value="discrimination-disability">Discrimination (Disability)</option>
                                            <option value="whistleblowing">Whistleblowing</option>
                                            <option value="constructive-dismissal">Constructive Dismissal</option>
                                            <option value="working-time-breach">Working Time Breach</option>
                                            <option value="holiday-pay-dispute">Holiday Pay Dispute</option>
                                            <option value="redundancy">Redundancy</option>
                                            <option value="breach-of-contract">Breach of Contract</option>
                                            <option value="general">General</option>
                                        </select>
                                    </div>
                                </div>

                                <div style={{ marginTop: '1rem' }}>
                                    <label style={{
                                        display: 'block',
                                        fontSize: '0.875rem',
                                        fontWeight: '600',
                                        color: '#374151',
                                        marginBottom: '0.5rem'
                                    }}>
                                        Case Summary
                                    </label>
                                    <textarea
                                        value={caseSummary}
                                        onChange={(e) => setCaseSummary(e.target.value)}
                                        rows={4}
                                        style={{
                                            width: '100%',
                                            padding: '0.75rem',
                                            border: '1px solid #d1d5db',
                                            borderRadius: '0.5rem',
                                            fontSize: '0.875rem',
                                            resize: 'vertical',
                                            boxSizing: 'border-box'
                                        }}
                                        placeholder="AI will generate a case summary based on uploaded documents..."
                                    />
                                </div>

                                {/* Tribunal Information Section */}
                                <div style={{ marginTop: '1.5rem' }}>
                                    <h4 style={{
                                        fontSize: '0.95rem',
                                        fontWeight: '600',
                                        color: '#1e293b',
                                        marginBottom: '1rem',
                                        borderBottom: '1px solid #e2e8f0',
                                        paddingBottom: '0.5rem'
                                    }}>
                                        Tribunal Information
                                    </h4>

                                    <div style={{
                                        display: 'grid',
                                        gridTemplateColumns: '1fr 1fr 1fr',
                                        gap: '1rem'
                                    }}>
                                        <div>
                                            <label style={{
                                                display: 'block',
                                                fontSize: '0.875rem',
                                                fontWeight: '600',
                                                color: '#374151',
                                                marginBottom: '0.5rem'
                                            }}>
                                                Tribunal Office
                                            </label>
                                            <input
                                                type="text"
                                                value={tribunalOffice}
                                                onChange={(e) => setTribunalOffice(e.target.value)}
                                                style={{
                                                    width: '100%',
                                                    padding: '0.75rem',
                                                    border: '1px solid #d1d5db',
                                                    borderRadius: '0.5rem',
                                                    fontSize: '0.875rem',
                                                    boxSizing: 'border-box'
                                                }}
                                                placeholder="Optional"
                                            />
                                        </div>

                                        <div>
                                            <label style={{
                                                display: 'block',
                                                fontSize: '0.875rem',
                                                fontWeight: '600',
                                                color: '#374151',
                                                marginBottom: '0.5rem'
                                            }}>
                                                Case Number
                                            </label>
                                            <input
                                                type="text"
                                                value={caseNumber}
                                                onChange={(e) => setCaseNumber(e.target.value)}
                                                style={{
                                                    width: '100%',
                                                    padding: '0.75rem',
                                                    border: '1px solid #d1d5db',
                                                    borderRadius: '0.5rem',
                                                    fontSize: '0.875rem',
                                                    boxSizing: 'border-box'
                                                }}
                                                placeholder="Optional"
                                            />
                                        </div>

                                        <div>
                                            <label style={{
                                                display: 'block',
                                                fontSize: '0.875rem',
                                                fontWeight: '600',
                                                color: '#374151',
                                                marginBottom: '0.5rem'
                                            }}>
                                                Date Received
                                            </label>
                                            <input
                                                type="text"
                                                value={dateReceived}
                                                onChange={(e) => setDateReceived(e.target.value)}
                                                style={{
                                                    width: '100%',
                                                    padding: '0.75rem',
                                                    border: '1px solid #d1d5db',
                                                    borderRadius: '0.5rem',
                                                    fontSize: '0.875rem',
                                                    boxSizing: 'border-box'
                                                }}
                                                placeholder="Optional"
                                            />
                                        </div>
                                    </div>
                                </div>

                                <div style={{
                                    display: 'grid',
                                    gridTemplateColumns: '1fr 1fr',
                                    gap: '1rem',
                                    marginTop: '1rem'
                                }}>
                                    <div>
                                        <label style={{
                                            display: 'block',
                                            fontSize: '0.875rem',
                                            fontWeight: '600',
                                            color: '#374151',
                                            marginBottom: '0.5rem'
                                        }}>
                                            Settlement Estimate
                                        </label>
                                        <input
                                            type="text"
                                            value={settlementEstimate}
                                            onChange={(e) => setSettlementEstimate(e.target.value)}
                                            style={{
                                                width: '100%',
                                                padding: '0.75rem',
                                                border: '1px solid #d1d5db',
                                                borderRadius: '0.5rem',
                                                fontSize: '0.875rem',
                                                boxSizing: 'border-box'
                                            }}
                                            placeholder="Optional"
                                        />
                                    </div>

                                    <div>
                                        <label style={{
                                            display: 'block',
                                            fontSize: '0.875rem',
                                            fontWeight: '600',
                                            color: '#374151',
                                            marginBottom: '0.5rem'
                                        }}>
                                            AI Confidence
                                        </label>
                                        <input
                                            type="text"
                                            value={aiConfidence}
                                            style={{
                                                width: '100%',
                                                padding: '0.75rem',
                                                border: '1px solid #d1d5db',
                                                borderRadius: '0.5rem',
                                                fontSize: '0.875rem',
                                                boxSizing: 'border-box'
                                            }}
                                            placeholder="AI confidence score"
                                            disabled
                                        />
                                    </div>
                                </div>
                            </div>
                        )}

                        {/* Action Buttons */}
                        <div style={{
                            marginTop: '2rem',
                            display: 'flex',
                            gap: '1rem',
                            justifyContent: 'flex-end'
                        }}>
                            <button
                                onClick={onClose}
                                style={{
                                    backgroundColor: '#f1f5f9',
                                    color: '#64748b',
                                    fontWeight: '600',
                                    padding: '0.75rem 1.5rem',
                                    borderRadius: '0.5rem',
                                    border: 'none',
                                    cursor: 'pointer',
                                    fontSize: '0.875rem'
                                }}
                            >
                                Cancel
                            </button>
                            <button
                                onClick={handleCreateClaim}
                                disabled={!extractedData}
                                style={{
                                    backgroundColor: extractedData ? '#7c3aed' : '#9ca3af',
                                    color: 'white',
                                    fontWeight: '600',
                                    padding: '0.75rem 1.5rem',
                                    borderRadius: '0.5rem',
                                    border: 'none',
                                    cursor: extractedData ? 'pointer' : 'not-allowed',
                                    fontSize: '0.875rem'
                                }}
                            >
                                Create Claim
                            </button>
                        </div>
                    </div>
                </div>
            </div>

            <style jsx>{`
                @keyframes spin {
                    0% { transform: rotate(0deg); }
                    100% { transform: rotate(360deg); }
                }
            `}</style>
        </>
    );
}
