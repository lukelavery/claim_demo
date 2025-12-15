import type { ExtractedClaimData } from '@/types/claim';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

interface AIAnalysisResponse {
    success: boolean;
    data?: {
        client_name?: { text: string };
        claimant_name?: { text: string };
        case_type?: string;
        case_summary?: string;
        settlement_estimate?: string;
        tribunal_office?: { text: string };
        case_number?: { text: string };
        date_received?: { text: string };
        overall_confidence: number;
    };
}

export const analysisAPI = {
    async analyzeClaim(caseId: string): Promise<ExtractedClaimData> {
        const response = await fetch(`${API_BASE_URL}/api/analysis/analyze/${caseId}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        });

        if (!response.ok) {
            throw new Error(`AI analysis failed: ${response.statusText}`);
        }

        const result: AIAnalysisResponse = await response.json();

        if (!result.success || !result.data) {
            throw new Error('AI analysis returned no data');
        }

        const data = result.data;
        return {
            clientName: data.client_name?.text || 'Unknown Client',
            claimantName: data.claimant_name?.text || 'Unknown Claimant',
            caseType: data.case_type || 'general',
            caseSummary: data.case_summary || 'No summary available',
            settlementEstimate: data.settlement_estimate || 'Unknown',
            tribunalOffice: data.tribunal_office?.text || '',
            caseNumber: data.case_number?.text || '',
            dateReceived: data.date_received?.text || '',
            aiConfidence: `${Math.round(data.overall_confidence * 100)}%`
        };
    },
};
