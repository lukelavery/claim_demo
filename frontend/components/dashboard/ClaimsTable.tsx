'use client';

import { useRouter } from 'next/navigation';
import type { Claim } from '@/types/claim';
import ClaimsTableHeader from './ClaimsTableHeader';
import ClaimRow from './ClaimRow';

interface ClaimsTableProps {
    claims: Claim[];
    isLoading: boolean;
}

export default function ClaimsTable({ claims, isLoading }: ClaimsTableProps) {
    const router = useRouter();

    const handleCreateClaim = () => {
        if (typeof window !== 'undefined') {
            window.dispatchEvent(new CustomEvent('openCreateClaimModal'));
        }
    };

    return (
        <div style={{
            backgroundColor: 'white',
            borderRadius: '0.75rem',
            boxShadow: '0 1px 3px 0 rgba(0, 0, 0, 0.1), 0 1px 2px 0 rgba(0, 0, 0, 0.06)',
            border: '1px solid #e2e8f0',
            overflow: 'hidden'
        }}>
            <ClaimsTableHeader onCreateClaim={handleCreateClaim} />

            <div style={{ overflowX: 'auto' }}>
                <table style={{
                    width: '100%',
                    borderCollapse: 'collapse'
                }}>
                    <thead>
                        <tr style={{
                            backgroundColor: '#f8fafc',
                            borderBottom: '1px solid #e2e8f0'
                        }}>
                            <th style={{
                                padding: '0.75rem 1.5rem',
                                textAlign: 'left',
                                fontSize: '0.75rem',
                                fontWeight: '600',
                                color: '#64748b',
                                textTransform: 'uppercase',
                                letterSpacing: '0.05em'
                            }}>
                                Case No.
                            </th>
                            <th style={{
                                padding: '0.75rem 1.5rem',
                                textAlign: 'left',
                                fontSize: '0.75rem',
                                fontWeight: '600',
                                color: '#64748b',
                                textTransform: 'uppercase',
                                letterSpacing: '0.05em'
                            }}>
                                Respondent
                            </th>
                            <th style={{
                                padding: '0.75rem 1.5rem',
                                textAlign: 'left',
                                fontSize: '0.75rem',
                                fontWeight: '600',
                                color: '#64748b',
                                textTransform: 'uppercase',
                                letterSpacing: '0.05em'
                            }}>
                                Claimant
                            </th>
                            <th style={{
                                padding: '0.75rem 1.5rem',
                                textAlign: 'left',
                                fontSize: '0.75rem',
                                fontWeight: '600',
                                color: '#64748b',
                                textTransform: 'uppercase',
                                letterSpacing: '0.05em'
                            }}>
                                Claim Type
                            </th>
                            <th style={{
                                padding: '0.75rem 1.5rem',
                                textAlign: 'left',
                                fontSize: '0.75rem',
                                fontWeight: '600',
                                color: '#64748b',
                                textTransform: 'uppercase',
                                letterSpacing: '0.05em'
                            }}>
                                Tribunal
                            </th>
                            <th style={{
                                padding: '0.75rem 1.5rem',
                                textAlign: 'left',
                                fontSize: '0.75rem',
                                fontWeight: '600',
                                color: '#64748b',
                                textTransform: 'uppercase',
                                letterSpacing: '0.05em'
                            }}>
                                Status
                            </th>
                            <th style={{
                                padding: '0.75rem 1.5rem',
                                textAlign: 'left',
                                fontSize: '0.75rem',
                                fontWeight: '600',
                                color: '#64748b',
                                textTransform: 'uppercase',
                                letterSpacing: '0.05em'
                            }}>
                                AI Confidence
                            </th>
                            <th style={{
                                padding: '0.75rem 1.5rem',
                                textAlign: 'left',
                                fontSize: '0.75rem',
                                fontWeight: '600',
                                color: '#64748b',
                                textTransform: 'uppercase',
                                letterSpacing: '0.05em'
                            }}>
                                Filed Date
                            </th>
                        </tr>
                    </thead>
                    <tbody>
                        {isLoading ? (
                            <tr>
                                <td colSpan={8} style={{
                                    padding: '2rem',
                                    textAlign: 'center',
                                    color: '#64748b'
                                }}>
                                    Loading claims from database...
                                </td>
                            </tr>
                        ) : claims.length === 0 ? (
                            <tr>
                                <td colSpan={8} style={{
                                    padding: '2rem',
                                    textAlign: 'center',
                                    color: '#64748b'
                                }}>
                                    No claims found. Create your first claim using the "Create New Claim" button above.
                                </td>
                            </tr>
                        ) : (
                            claims.map((claim) => (
                                <ClaimRow
                                    key={claim.id}
                                    claim={claim}
                                    onClick={() => router.push(`/claim/${claim.id}`)}
                                />
                            ))
                        )}
                    </tbody>
                </table>
            </div>
        </div>
    );
}
