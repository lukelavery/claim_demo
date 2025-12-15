import { useState } from 'react';
import { Document } from '@/types/document';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export function useDocumentActions() {
    const [deletingDocumentId, setDeletingDocumentId] = useState<number | null>(null);

    const viewDocument = async (document: Document) => {
        try {
            const response = await fetch(
                `${API_BASE_URL}/api/documents/download/${encodeURIComponent(document.storage_path)}`
            );

            if (response.ok) {
                const data = await response.json();
                if (data.download_url) {
                    window.open(data.download_url, '_blank');
                } else {
                    alert('Unable to retrieve document URL');
                }
            } else {
                const errorData = await response.json();
                alert(`Failed to open document: ${errorData.detail || 'Unknown error'}`);
            }
        } catch (error) {
            alert(`Failed to open document: ${error instanceof Error ? error.message : 'Unknown error'}`);
        }
    };

    const deleteDocument = async (
        document: Document,
        onSuccess: (documentId: number) => void
    ): Promise<boolean> => {
        if (!document.id) {
            alert('Cannot delete document: Missing document ID');
            return false;
        }

        if (!confirm(`Are you sure you want to delete "${document.name}"? This action cannot be undone.`)) {
            return false;
        }

        try {
            setDeletingDocumentId(document.id);

            const response = await fetch(
                `${API_BASE_URL}/api/documents/by-id/${document.id}`,
                { method: 'DELETE' }
            );

            if (response.ok) {
                onSuccess(document.id);
                return true;
            } else {
                const errorData = await response.json();
                alert(`Failed to delete document: ${errorData.detail || 'Unknown error'}`);
                return false;
            }
        } catch (error) {
            alert(`Failed to delete document: ${error instanceof Error ? error.message : 'Unknown error'}`);
            return false;
        } finally {
            setDeletingDocumentId(null);
        }
    };

    return {
        viewDocument,
        deleteDocument,
        deletingDocumentId
    };
}
