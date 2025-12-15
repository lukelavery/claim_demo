import { useState } from 'react';

interface UseFileUploadOptions {
    caseId: string;
    onUploadStart?: () => void;
    onSuccess?: () => void;
    onError?: (error: string) => void;
}

export function useFileUpload({ caseId, onUploadStart, onSuccess, onError }: UseFileUploadOptions) {
    const [uploadedFiles, setUploadedFiles] = useState<File[]>([]);
    const [isUploading, setIsUploading] = useState(false);
    const [uploadingFileCount, setUploadingFileCount] = useState(0);

    const uploadFiles = async (files: File[]) => {
        if (!files.length || !caseId) return;

        onUploadStart?.();
        setIsUploading(true);
        setUploadingFileCount(files.length);

        try {
            const uploadPromises = files.map(async (file) => {
                const formData = new FormData();
                formData.append('file', file);
                formData.append('case_id', caseId);
                formData.append('document_type', 'additional_document');

                const response = await fetch('http://localhost:8000/api/documents/upload', {
                    method: 'POST',
                    body: formData,
                });

                if (!response.ok) {
                    throw new Error(`Failed to upload ${file.name}`);
                }

                return await response.json();
            });

            const uploadResults = await Promise.all(uploadPromises);
            console.log('✅ Documents uploaded:', uploadResults);
            setUploadedFiles(prev => [...prev, ...files]);
            onSuccess?.();
        } catch (error) {
            console.error('Upload failed:', error);
            const errorMsg = error instanceof Error ? error.message : 'Unknown error';
            onError?.(errorMsg);
        } finally {
            setIsUploading(false);
        }
    };

    const handleFileInput = (e: React.ChangeEvent<HTMLInputElement>) => {
        const files = Array.from(e.target.files || []);
        uploadFiles(files);
    };

    const handleDrop = (e: React.DragEvent) => {
        e.preventDefault();
        const files = Array.from(e.dataTransfer.files);
        uploadFiles(files);
    };

    return {
        uploadedFiles,
        isUploading,
        uploadingFileCount,
        uploadFiles,
        handleFileInput,
        handleDrop,
    };
}
