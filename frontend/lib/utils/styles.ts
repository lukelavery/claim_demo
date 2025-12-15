export interface StatusStyle {
    backgroundColor: string;
    color: string;
}

export function getStatusStyle(status: string): StatusStyle {
    switch (status.toLowerCase()) {
        case 'case submitted':
            return { backgroundColor: '#e0e7ff', color: '#4f46e5' };
        case 'case management':
            return { backgroundColor: '#fef3c7', color: '#d97706' };
        case 'settlement':
            return { backgroundColor: '#dcfce7', color: '#16a34a' };
        case 'tribunal hearing':
            return { backgroundColor: '#fee2e2', color: '#dc2626' };
        case 'acas conciliation':
            return { backgroundColor: '#dbeafe', color: '#3b82f6' };
        default:
            return { backgroundColor: '#f1f5f9', color: '#64748b' };
    }
}

export function getConfidenceColor(confidence: number): string {
    if (confidence >= 0.75) return '#059669';
    if (confidence >= 0.5) return '#d97706';
    return '#dc2626';
}
