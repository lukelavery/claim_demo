import { useState, useEffect } from 'react';
import { Document } from '@/types/document';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export function useDocuments(caseId: string, uploadTrigger?: any) {
    const [documents, setDocuments] = useState<Document[]>([]);
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        const fetchDocuments = async () => {
            if (!caseId) return;

            try {
                setIsLoading(true);
                setError(null);

                const response = await fetch(`${API_BASE_URL}/api/documents/case/${caseId}`);

                if (response.ok) {
                    const data = await response.json();
                    setDocuments(data.documents || []);
                } else {
                    setError('Failed to load documents');
                }
            } catch (err) {
                setError(err instanceof Error ? err.message : 'Failed to load documents');
            } finally {
                setIsLoading(false);
            }
        };

        fetchDocuments();
    }, [caseId, uploadTrigger]);

    return { documents, isLoading, error, setDocuments };
}
