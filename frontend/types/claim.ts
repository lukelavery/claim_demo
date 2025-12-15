export interface Claim {
    id: number;
    case_id: string;
    case_number?: string;
    client_name: string;
    claimant_name: string;
    case_type: string;
    status: string;
    tribunal_office?: string;
    ai_confidence?: number;
    ai_confidence_display?: string;
    filed_date: string;
    settlement_estimate?: string;
    documents_count?: number;
}

// Extended claim details used in claim detail page
export interface ClaimDetails extends Claim {
    case_summary: string;
    documents_analyzed: string[];
    key_facts: string[];
    relevant_laws: string[];
    created_at: string;
    updated_at: string;
    date_received?: string;
}

export interface ExtractedClaimData {
    clientName: string;
    claimantName: string;
    caseType: string;
    caseSummary: string;
    settlementEstimate: string;
    tribunalOffice: string;
    caseNumber: string;
    dateReceived: string;
    aiConfidence: string;
}

export interface CreateClaimFormData {
    clientName: string;
    claimantName: string;
    caseType: string;
    caseSummary: string;
    settlementEstimate: string;
    tribunalOffice: string;
    caseNumber: string;
    dateReceived: string;
}

// Props interface for tab components in claim detail page
export interface TabComponentProps {
    claim: ClaimDetails;
    formatDate: (dateString: string) => string;
    formatCaseType: (caseType: string) => string;
}
