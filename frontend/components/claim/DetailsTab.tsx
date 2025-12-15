import { TabComponentProps } from '@/types/claim';

export default function DetailsTab({ claim, formatDate, formatCaseType }: TabComponentProps) {
    return (
        <div>
            <h2 style={{
                fontSize: '1.5rem',
                fontWeight: '700',
                color: '#1e293b',
                margin: '0 0 1.5rem 0'
            }}>
                Case Details
            </h2>

            <div style={{ display: 'grid', gap: '2rem' }}>
                {/* Case Summary */}
                <div>
                    <h3 style={{
                        fontSize: '1.125rem',
                        fontWeight: '600',
                        color: '#374151',
                        margin: '0 0 1rem 0'
                    }}>
                        Case Summary
                    </h3>
                    <div style={{
                        backgroundColor: '#f8fafc',
                        padding: '1.5rem',
                        borderRadius: '0.75rem',
                        border: '1px solid #e2e8f0'
                    }}>
                        <p style={{
                            color: '#374151',
                            lineHeight: '1.6',
                            margin: 0
                        }}>
                            {claim.case_summary || 'No case summary available.'}
                        </p>
                    </div>
                </div>

                {/* Tribunal Information */}
                <div>
                    <h3 style={{
                        fontSize: '1.125rem',
                        fontWeight: '600',
                        color: '#374151',
                        margin: '0 0 1rem 0'
                    }}>
                        Tribunal Information
                    </h3>
                    <div style={{
                        display: 'grid',
                        gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
                        gap: '1rem'
                    }}>
                        <div style={{
                            backgroundColor: '#f8fafc',
                            padding: '1rem',
                            borderRadius: '0.5rem',
                            border: '1px solid #e2e8f0'
                        }}>
                            <p style={{
                                fontSize: '0.875rem',
                                fontWeight: '600',
                                color: '#64748b',
                                margin: '0 0 0.25rem 0'
                            }}>
                                Tribunal Office
                            </p>
                            <p style={{
                                fontSize: '1rem',
                                fontWeight: '600',
                                color: '#1e293b',
                                margin: 0
                            }}>
                                {claim.tribunal_office || 'Not specified'}
                            </p>
                        </div>

                        <div style={{
                            backgroundColor: '#f8fafc',
                            padding: '1rem',
                            borderRadius: '0.5rem',
                            border: '1px solid #e2e8f0'
                        }}>
                            <p style={{
                                fontSize: '0.875rem',
                                fontWeight: '600',
                                color: '#64748b',
                                margin: '0 0 0.25rem 0'
                            }}>
                                Case Number
                            </p>
                            <p style={{
                                fontSize: '1rem',
                                fontWeight: '600',
                                color: '#1e293b',
                                margin: 0
                            }}>
                                {claim.case_number || 'Not specified'}
                            </p>
                        </div>

                        <div style={{
                            backgroundColor: '#f8fafc',
                            padding: '1rem',
                            borderRadius: '0.5rem',
                            border: '1px solid #e2e8f0'
                        }}>
                            <p style={{
                                fontSize: '0.875rem',
                                fontWeight: '600',
                                color: '#64748b',
                                margin: '0 0 0.25rem 0'
                            }}>
                                Date Received
                            </p>
                            <p style={{
                                fontSize: '1rem',
                                fontWeight: '600',
                                color: '#1e293b',
                                margin: 0
                            }}>
                                {claim.date_received || 'Not specified'}
                            </p>
                        </div>
                    </div>
                </div>

                {/* Case Information */}
                <div>
                    <h3 style={{
                        fontSize: '1.125rem',
                        fontWeight: '600',
                        color: '#374151',
                        margin: '0 0 1rem 0'
                    }}>
                        Case Information
                    </h3>
                    <div style={{
                        display: 'grid',
                        gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
                        gap: '1rem'
                    }}>
                        <div style={{
                            backgroundColor: '#f8fafc',
                            padding: '1rem',
                            borderRadius: '0.5rem',
                            border: '1px solid #e2e8f0'
                        }}>
                            <p style={{
                                fontSize: '0.875rem',
                                fontWeight: '600',
                                color: '#64748b',
                                margin: '0 0 0.25rem 0'
                            }}>
                                Case ID
                            </p>
                            <p style={{
                                fontSize: '1rem',
                                fontWeight: '600',
                                color: '#1e293b',
                                margin: 0
                            }}>
                                {claim.case_id}
                            </p>
                        </div>

                        <div style={{
                            backgroundColor: '#f8fafc',
                            padding: '1rem',
                            borderRadius: '0.5rem',
                            border: '1px solid #e2e8f0'
                        }}>
                            <p style={{
                                fontSize: '0.875rem',
                                fontWeight: '600',
                                color: '#64748b',
                                margin: '0 0 0.25rem 0'
                            }}>
                                Case Type
                            </p>
                            <p style={{
                                fontSize: '1rem',
                                fontWeight: '600',
                                color: '#1e293b',
                                margin: 0
                            }}>
                                {formatCaseType(claim.case_type)}
                            </p>
                        </div>

                        <div style={{
                            backgroundColor: '#f8fafc',
                            padding: '1rem',
                            borderRadius: '0.5rem',
                            border: '1px solid #e2e8f0'
                        }}>
                            <p style={{
                                fontSize: '0.875rem',
                                fontWeight: '600',
                                color: '#64748b',
                                margin: '0 0 0.25rem 0'
                            }}>
                                Status
                            </p>
                            <p style={{
                                fontSize: '1rem',
                                fontWeight: '600',
                                color: '#1e293b',
                                margin: 0
                            }}>
                                {claim.status}
                            </p>
                        </div>

                        <div style={{
                            backgroundColor: '#f8fafc',
                            padding: '1rem',
                            borderRadius: '0.5rem',
                            border: '1px solid #e2e8f0'
                        }}>
                            <p style={{
                                fontSize: '0.875rem',
                                fontWeight: '600',
                                color: '#64748b',
                                margin: '0 0 0.25rem 0'
                            }}>
                                Settlement Estimate
                            </p>
                            <p style={{
                                fontSize: '1rem',
                                fontWeight: '600',
                                color: '#1e293b',
                                margin: 0
                            }}>
                                {claim.settlement_estimate || 'Not specified'}
                            </p>
                        </div>

                        <div style={{
                            backgroundColor: '#f8fafc',
                            padding: '1rem',
                            borderRadius: '0.5rem',
                            border: '1px solid #e2e8f0'
                        }}>
                            <p style={{
                                fontSize: '0.875rem',
                                fontWeight: '600',
                                color: '#64748b',
                                margin: '0 0 0.25rem 0'
                            }}>
                                Documents
                            </p>
                            <p style={{
                                fontSize: '1rem',
                                fontWeight: '600',
                                color: '#1e293b',
                                margin: 0
                            }}>
                                {claim.documents_count} files
                            </p>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
}