// Enhanced document service with optional Firebase client-side uploads
import { storage } from './firebase';
import { ref, uploadBytes, getDownloadURL, deleteObject } from 'firebase/storage';
import { v4 as uuidv4 } from 'uuid';

export interface DocumentUploadOptions {
    useClientSideUpload?: boolean; // If true, upload directly to Firebase from client
    case_id?: string;
    client_name?: string;
    claimant_name?: string;
    document_type?: string;
}

export class EnhancedDocumentService {
    private baseUrl: string;

    constructor(baseUrl: string = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000') {
        this.baseUrl = baseUrl;
    }

    async uploadDocument(file: File, options: DocumentUploadOptions = {}) {
        if (options.useClientSideUpload) {
            return this.uploadToFirebaseDirectly(file, options);
        } else {
            return this.uploadViaBackend(file, options);
        }
    }

    private async uploadViaBackend(file: File, options: DocumentUploadOptions) {
        const formData = new FormData();
        formData.append('file', file);

        if (options.case_id) formData.append('case_id', options.case_id);
        if (options.client_name) formData.append('client_name', options.client_name);
        if (options.claimant_name) formData.append('claimant_name', options.claimant_name);
        if (options.document_type) formData.append('document_type', options.document_type);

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

    private async uploadToFirebaseDirectly(file: File, options: DocumentUploadOptions) {
        try {
            // Generate unique filename
            const fileExtension = file.name.split('.').pop();
            const uniqueFilename = `${uuidv4()}.${fileExtension}`;

            // Create storage path
            const storagePath = options.case_id
                ? `documents/${options.case_id}/${uniqueFilename}`
                : `documents/general/${uniqueFilename}`;

            // Upload to Firebase Storage
            const storageRef = ref(storage, storagePath);
            const snapshot = await uploadBytes(storageRef, file);

            // Get download URL
            const downloadURL = await getDownloadURL(snapshot.ref);

            // Optionally notify backend about the upload for metadata storage
            const metadata = {
                filename: file.name,
                storage_path: storagePath,
                unique_filename: uniqueFilename,
                download_url: downloadURL,
                size: file.size,
                content_type: file.type,
                case_id: options.case_id,
                client_name: options.client_name,
                claimant_name: options.claimant_name,
                document_type: options.document_type,
                uploaded_at: new Date().toISOString()
            };

            // Store metadata in backend (optional)
            try {
                await fetch(`${this.baseUrl}/api/documents/metadata`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(metadata)
                });
            } catch (error) {
                console.warn('Failed to store metadata in backend:', error);
            }

            return {
                success: true,
                message: 'Document uploaded successfully (client-side)',
                data: metadata
            };

        } catch (error) {
            console.error('Firebase upload failed:', error);
            throw new Error(`Firebase upload failed: ${error instanceof Error ? error.message : 'Unknown error'}`);
        }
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

    async deleteDocument(storagePath: string, useClientSideDelete: boolean = false) {
        if (useClientSideDelete) {
            return this.deleteFromFirebaseDirectly(storagePath);
        } else {
            return this.deleteViaBackend(storagePath);
        }
    }

    private async deleteViaBackend(storagePath: string) {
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

    private async deleteFromFirebaseDirectly(storagePath: string) {
        try {
            const storageRef = ref(storage, storagePath);
            await deleteObject(storageRef);

            return {
                success: true,
                message: 'Document deleted successfully (client-side)',
                storage_path: storagePath
            };
        } catch (error) {
            console.error('Firebase delete failed:', error);
            throw new Error(`Firebase delete failed: ${error instanceof Error ? error.message : 'Unknown error'}`);
        }
    }

    async healthCheck() {
        const response = await fetch(`${this.baseUrl}/api/documents/health`);
        return await response.json();
    }
}

// Export enhanced instance
export const enhancedDocumentService = new EnhancedDocumentService();