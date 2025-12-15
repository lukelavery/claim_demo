// API utilities

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface DocumentUploadResponse {
    success: boolean;
    message: string;
    data?: {
        document_id: string;
        filename: string;
        storage_path: string;
        download_url: string;
        size: number;
        content_type: string;
        case_id?: string;
        client_name?: string;
        claimant_name?: string;
        document_type: string;
        uploaded_at: string;
    };
}

// Chronology types
export interface ChronologyEvent {
    date: string;
    title: string;
    description: string;
    event_type: string;
    importance: number;
    confidence: number;
    participants?: string[];
    location?: string;
    source_document: string;
    source_page?: number;
}

export interface DocumentUploadRequest {
    file: File;
    case_id?: string;
    client_name?: string;
    claimant_name?: string;
    document_type?: string;
}

export class DocumentAPI {
    private baseUrl: string;

    constructor(baseUrl: string = API_BASE_URL) {
        this.baseUrl = baseUrl;
    }

    async uploadDocument(request: DocumentUploadRequest): Promise<DocumentUploadResponse> {
        const formData = new FormData();
        formData.append('file', request.file);

        if (request.case_id) formData.append('case_id', request.case_id);
        if (request.client_name) formData.append('client_name', request.client_name);
        if (request.claimant_name) formData.append('claimant_name', request.claimant_name);
        if (request.document_type) formData.append('document_type', request.document_type);

        const response = await fetch(`${this.baseUrl}/api/documents/upload`, {
            method: 'POST',
            body: formData,
        });

        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.detail || `Upload failed with status ${response.status}`);
        }

        return await response.json();
    }

    async getCaseDocuments(caseId: string) {
        const response = await fetch(`${this.baseUrl}/api/documents/case/${caseId}`);

        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.detail || `Failed to get documents with status ${response.status}`);
        }

        return await response.json();
    }

    async getDocumentDownloadUrl(storagePath: string, expiresIn: number = 3600) {
        const response = await fetch(
            `${this.baseUrl}/api/documents/download/${encodeURIComponent(storagePath)}?expires_in=${expiresIn}`
        );

        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.detail || `Failed to get download URL with status ${response.status}`);
        }

        return await response.json();
    }

    async deleteDocument(storagePath: string) {
        const response = await fetch(
            `${this.baseUrl}/api/documents/${encodeURIComponent(storagePath)}`,
            { method: 'DELETE' }
        );

        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.detail || `Failed to delete document with status ${response.status}`);
        }

        return await response.json();
    }

    async healthCheck() {
        const response = await fetch(`${this.baseUrl}/api/documents/health`);
        return await response.json();
    }

    // Document Generation Methods

    async generateResponseForm(claimId: number) {
        const response = await fetch(
            `${this.baseUrl}/api/documents/generate/response-form/${claimId}`,
            { method: 'POST' }
        );

        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.detail || `Failed to generate response form with status ${response.status}`);
        }

        return await response.json();
    }

    async generateGroundsOfResistance(claimId: number) {
        const response = await fetch(
            `${this.baseUrl}/api/documents/generate/grounds-of-resistance/${claimId}`,
            { method: 'POST' }
        );

        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.detail || `Failed to generate grounds of resistance with status ${response.status}`);
        }

        return await response.json();
    }

    async generateCourtBundle(claimId: number, caseId: string) {
        // First, auto-organize the documents
        try {
            await this.autoOrganizeDocuments(caseId);
        } catch (error) {
            console.warn('Auto-organize failed, continuing with bundle generation:', error);
            // Continue anyway - documents might already be organized
        }

        // Generate the bundle
        const response = await fetch(
            `${this.baseUrl}/api/documents/generate/court-bundle/${claimId}`,
            { method: 'POST' }
        );

        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.detail || `Failed to generate court bundle with status ${response.status}`);
        }

        return await response.json();
    }

    async autoOrganizeDocuments(caseId: string) {
        const response = await fetch(
            `${this.baseUrl}/api/documents/auto-organize/${caseId}`,
            { method: 'POST' }
        );

        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.detail || `Failed to auto-organize documents with status ${response.status}`);
        }

        return await response.json();
    }

    async updateBundleMetadata(
        documentId: number,
        metadata: {
            bundle_section?: string;
            bundle_order?: number;
            bundle_date?: string;
            bundle_name?: string;
        }
    ) {
        const response = await fetch(
            `${this.baseUrl}/api/documents/bundle-metadata/${documentId}`,
            {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(metadata)
            }
        );

        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.detail || `Failed to update bundle metadata with status ${response.status}`);
        }

        return await response.json();
    }
}

// Chronology API
export class ChronologyAPI {
    private baseUrl: string;

    constructor(baseUrl: string = API_BASE_URL) {
        this.baseUrl = baseUrl;
    }

    async getCaseChronology(
        caseId: string,
        minImportance: number = 1,
        limit: number = 50
    ): Promise<{
        case_id: string;
        total_events_found: number;
        filtered_events: number;
        returned_events: number;
        min_importance_filter: number;
        statistics: any;
        timeline: ChronologyEvent[];
    }> {
        const params = new URLSearchParams({
            min_importance: minImportance.toString(),
            limit: limit.toString()
        });

        const response = await fetch(
            `${this.baseUrl}/api/v1/chronology/case/${caseId}?${params}`
        );

        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.detail || `Failed to get chronology with status ${response.status}`);
        }

        return await response.json();
    }

    async getChronologySummary(caseId: string): Promise<{
        case_id: string;
        summary: string;
        key_events: Array<{
            date: string;
            title: string;
            event_type: string;
            importance: number;
        }>;
        timeline_span: {
            start_date: string;
            end_date: string;
            duration_days: number;
        } | null;
        event_types: Record<string, number>;
        total_events: number;
    }> {
        const response = await fetch(
            `${this.baseUrl}/api/v1/chronology/case/${caseId}/summary`
        );

        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.detail || `Failed to get chronology summary with status ${response.status}`);
        }

        return await response.json();
    }

    async getSupportedEventTypes(): Promise<any> {
        const response = await fetch(
            `${this.baseUrl}/api/v1/chronology/event-types`
        );

        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.detail || `Failed to get event types with status ${response.status}`);
        }

        return await response.json();
    }
}

// Export a default instance
export const documentAPI = new DocumentAPI();
export const chronologyAPI = new ChronologyAPI();