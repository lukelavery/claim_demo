import { useRouter } from 'next/navigation';

interface ClaimHeaderProps {
    claim: any;
    onDelete: () => void;
}

export default function ClaimHeader({ claim, onDelete }: ClaimHeaderProps) {
    const router = useRouter();

    const formatDate = (dateString: string) => {
        return new Date(dateString).toLocaleDateString('en-GB', {
            year: 'numeric',
            month: 'long',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    };

    const formatCaseType = (caseType: string) => {
        const typeMap: Record<string, string> = {
            'unfair-dismissal': 'Unfair Dismissal',
            'discrimination-race': 'Discrimination (Race)',
            'discrimination-sex': 'Discrimination (Sex)',
            'discrimination-age': 'Discrimination (Age)',
            'discrimination-disability': 'Discrimination (Disability)',
            'whistleblowing': 'Whistleblowing',
            'constructive-dismissal': 'Constructive Dismissal',
            'working-time-breach': 'Working Time Breach',
            'holiday-pay-dispute': 'Holiday Pay Dispute',
            'redundancy': 'Redundancy',
            'breach-of-contract': 'Breach of Contract',
            'general': 'General'
        };

        return typeMap[caseType] || caseType.replace(/-/g, ' ').replace(/\b\w/g, (l: string) => l.toUpperCase());
    };

    return (
        <div style={{
            backgroundColor: 'white',
            padding: '2rem',
            borderRadius: '1rem',
            boxShadow: '0 1px 3px 0 rgba(0, 0, 0, 0.1)',
            border: '1px solid #e2e8f0',
            marginBottom: '2rem'
        }}>
            <div style={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'flex-start',
                marginBottom: '1.5rem'
            }}>
                <div style={{ flex: 1 }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: '1rem' }}>
                        <button
                            onClick={() => router.push('/')}
                            style={{
                                backgroundColor: '#f1f5f9',
                                color: '#64748b',
                                border: 'none',
                                padding: '0.5rem',
                                borderRadius: '0.5rem',
                                cursor: 'pointer',
                                display: 'flex',
                                alignItems: 'center',
                                fontSize: '1.25rem'
                            }}
                        >
                            ←
                        </button>
                        <h1 style={{
                            fontSize: '1.875rem',
                            fontWeight: '700',
                            color: '#1e293b',
                            margin: 0
                        }}>
                            Claim #{claim.id}
                        </h1>
                        <span style={{
                            backgroundColor: '#e0e7ff',
                            color: '#4f46e5',
                            padding: '0.25rem 0.75rem',
                            borderRadius: '9999px',
                            fontSize: '0.75rem',
                            fontWeight: '600'
                        }}>
                            {claim.status}
                        </span>
                    </div>

                    <div style={{
                        display: 'grid',
                        gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))',
                        gap: '1.5rem'
                    }}>
                        <div>
                            <h3 style={{
                                fontSize: '0.875rem',
                                fontWeight: '600',
                                color: '#64748b',
                                textTransform: 'uppercase',
                                letterSpacing: '0.05em',
                                margin: '0 0 0.5rem 0'
                            }}>
                                Respondent
                            </h3>
                            <p style={{
                                fontSize: '1.125rem',
                                fontWeight: '600',
                                color: '#1e293b',
                                margin: 0
                            }}>
                                {claim.client_name}
                            </p>
                        </div>

                        <div>
                            <h3 style={{
                                fontSize: '0.875rem',
                                fontWeight: '600',
                                color: '#64748b',
                                textTransform: 'uppercase',
                                letterSpacing: '0.05em',
                                margin: '0 0 0.5rem 0'
                            }}>
                                Claimant
                            </h3>
                            <p style={{
                                fontSize: '1.125rem',
                                fontWeight: '600',
                                color: '#1e293b',
                                margin: 0
                            }}>
                                {claim.claimant_name}
                            </p>
                        </div>

                        <div>
                            <h3 style={{
                                fontSize: '0.875rem',
                                fontWeight: '600',
                                color: '#64748b',
                                textTransform: 'uppercase',
                                letterSpacing: '0.05em',
                                margin: '0 0 0.5rem 0'
                            }}>
                                Case Type
                            </h3>
                            <p style={{
                                fontSize: '1.125rem',
                                fontWeight: '600',
                                color: '#1e293b',
                                margin: 0
                            }}>
                                {formatCaseType(claim.case_type)}
                            </p>
                        </div>

                        <div>
                            <h3 style={{
                                fontSize: '0.875rem',
                                fontWeight: '600',
                                color: '#64748b',
                                textTransform: 'uppercase',
                                letterSpacing: '0.05em',
                                margin: '0 0 0.5rem 0'
                            }}>
                                Settlement Estimate
                            </h3>
                            <p style={{
                                fontSize: '1.125rem',
                                fontWeight: '600',
                                color: '#059669',
                                margin: 0
                            }}>
                                {claim.settlement_estimate || 'TBD'}
                            </p>
                        </div>
                    </div>
                </div>

                <div style={{ textAlign: 'right' }}>
                    <div style={{
                        backgroundColor: '#f0f9ff',
                        color: '#0369a1',
                        padding: '0.5rem 1rem',
                        borderRadius: '0.5rem',
                        fontSize: '0.875rem',
                        fontWeight: '600',
                        marginBottom: '0.5rem'
                    }}>
                        AI Confidence: {claim.ai_confidence_display || '0%'}
                    </div>
                    <p style={{
                        fontSize: '0.875rem',
                        color: '#64748b',
                        margin: '0 0 1rem 0'
                    }}>
                        Filed: {formatDate(claim.filed_date)}
                    </p>
                    <button
                        onClick={onDelete}
                        style={{
                            backgroundColor: '#fef2f2',
                            color: '#dc2626',
                            border: '1px solid #fecaca',
                            padding: '0.5rem 1rem',
                            borderRadius: '0.5rem',
                            fontSize: '0.875rem',
                            fontWeight: '600',
                            cursor: 'pointer',
                            transition: 'all 0.2s',
                            display: 'flex',
                            alignItems: 'center',
                            gap: '0.5rem',
                            marginLeft: 'auto'
                        }}
                        onMouseEnter={(e) => {
                            e.currentTarget.style.backgroundColor = '#fee2e2';
                            e.currentTarget.style.borderColor = '#fca5a5';
                        }}
                        onMouseLeave={(e) => {
                            e.currentTarget.style.backgroundColor = '#fef2f2';
                            e.currentTarget.style.borderColor = '#fecaca';
                        }}
                    >
                        🗑️ Delete Claim
                    </button>
                </div>
            </div>
        </div>
    );
}
