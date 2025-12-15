const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface DocumentUploadOptions {
    file: File;
    caseId: string;
    documentType?: string;
}

export const documentsAPI = {
    async upload({ file, caseId, documentType = 'claim_document' }: DocumentUploadOptions) {
        const formData = new FormData();
        formData.append('file', file);
        formData.append('case_id', caseId);
        formData.append('document_type', documentType);

        const response = await fetch(`${API_BASE_URL}/api/documents/upload`, {
            method: 'POST',
            body: formData,
        });

        if (!response.ok) {
            throw new Error(`Failed to upload ${file.name}`);
        }

        return response.json();
    },

    async uploadMultiple(files: File[], caseId: string, documentType?: string) {
        const uploadPromises = files.map(file =>
            this.upload({ file, caseId, documentType })
        );
        return Promise.all(uploadPromises);
    },
};
