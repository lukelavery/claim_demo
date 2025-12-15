import { useState } from 'react';
import type { Claim } from '@/types/claim';
import StatusBadge from '@/components/ui/StatusBadge';
import ConfidenceCircle from '@/components/ui/ConfidenceCircle';
import { formatDate, formatCaseType } from '@/lib/utils/formatters';

interface ClaimRowProps {
    claim: Claim;
    onClick: () => void;
}

export default function ClaimRow({ claim, onClick }: ClaimRowProps) {
    const [isHovered, setIsHovered] = useState(false);

    return (
        <tr
            style={{
                borderBottom: '1px solid #f1f5f9',
                cursor: 'pointer',
                transition: 'background-color 0.2s',
                backgroundColor: isHovered ? '#f8fafc' : 'transparent'
            }}
            onClick={onClick}
            onMouseEnter={() => setIsHovered(true)}
            onMouseLeave={() => setIsHovered(false)}
        >
            <td style={{ padding: '1rem 1.5rem', fontSize: '0.875rem', color: '#1e293b', fontWeight: '600' }}>
                {claim.case_number || `#${claim.id}`}
            </td>
            <td style={{ padding: '1rem 1.5rem', fontSize: '0.875rem', color: '#1e293b' }}>
                {claim.client_name}
            </td>
            <td style={{ padding: '1rem 1.5rem', fontSize: '0.875rem', color: '#64748b' }}>
                {claim.claimant_name}
            </td>
            <td style={{ padding: '1rem 1.5rem', fontSize: '0.875rem', color: '#64748b' }}>
                {formatCaseType(claim.case_type)}
            </td>
            <td style={{ padding: '1rem 1.5rem', fontSize: '0.875rem', color: '#64748b' }}>
                {claim.tribunal_office || 'Not specified'}
            </td>
            <td style={{ padding: '1rem 1.5rem' }}>
                <StatusBadge status={claim.status} />
            </td>
            <td style={{ padding: '1rem 1.5rem' }}>
                <ConfidenceCircle
                    confidence={claim.ai_confidence || 0}
                    displayText={claim.ai_confidence_display || '0%'}
                />
            </td>
            <td style={{ padding: '1rem 1.5rem', fontSize: '0.875rem', color: '#64748b' }}>
                {formatDate(claim.filed_date)}
            </td>
        </tr>
    );
}
