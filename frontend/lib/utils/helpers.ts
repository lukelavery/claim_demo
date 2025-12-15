export function generateCaseId(): string {
    return `case-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
}

export function calculateAverageSettlement(claims: any[]): number {
    if (claims.length === 0) return 0;

    const total = claims.reduce((acc, claim) => {
        const estimate = claim.settlement_estimate?.replace(/[£,]/g, '');
        return acc + (estimate ? parseFloat(estimate) : 0);
    }, 0);

    return Math.round(total / claims.length);
}

export function calculateSettlementRate(claims: any[]): number {
    if (claims.length === 0) return 0;

    const settledClaims = claims.filter(c => c.status === 'Settlement').length;
    return Math.round((settledClaims / claims.length) * 100);
}
