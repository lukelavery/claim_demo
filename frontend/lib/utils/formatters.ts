export function formatDate(dateString: string): string {
    return new Date(dateString).toLocaleDateString('en-GB', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
    });
}

export function formatCaseType(caseType: string): string {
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
}

export function formatStatusDisplay(status: string): string {
    if (status.toLowerCase() === 'case submitted') {
        return 'Submitted';
    }
    return status;
}
