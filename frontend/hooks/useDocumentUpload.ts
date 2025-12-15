import { useState } from 'react';
import { documentsAPI } from '@/lib/api/documents';
import { analysisAPI } from '@/lib/api/analysis';
import type { ExtractedClaimData } from '@/types/claim';

interface UseDocumentUploadOptions {
    onSuccess?: (extractedData: ExtractedClaimData) => void;
    onError?: (error: string) => void;
}

export function useDocumentUpload({ onSuccess, onError }: UseDocumentUploadOptions) {
    const [uploadedFiles, setUploadedFiles] = useState<File[]>([]);
    const [isProcessing, setIsProcessing] = useState(false);
    const [extractedData, setExtractedData] = useState<ExtractedClaimData | null>(null);
    const [errorMessage, setErrorMessage] = useState('');

    const uploadFiles = async (files: File[], caseId: string) => {
        if (!files.length || !caseId) return;

        setUploadedFiles(prev => [...prev, ...files]);
        setIsProcessing(true);
        setErrorMessage('');

        try {
            // Upload files to Firebase via backend API
            const uploadResults = await documentsAPI.uploadMultiple(files, caseId);
            console.log('✅ Documents uploaded immediately to Firebase:', uploadResults);

            // Call AI analysis API after successful upload
            try {
                const analysisResult = await analysisAPI.analyzeClaim(caseId);
                console.log('🧠 AI Analysis completed:', analysisResult);

                setIsProcessing(false);
                setExtractedData(analysisResult);
                onSuccess?.(analysisResult);

            } catch (analysisError) {
                console.error('AI Analysis failed:', analysisError);
                setIsProcessing(false);
                setExtractedData(null);

                const errorMsg = analysisError instanceof Error
                    ? analysisError.message
                    : 'Unknown error occurred';
                const fullErrorMsg = `AI Analysis failed: ${errorMsg}. Please fill out the form manually.`;

                setErrorMessage(fullErrorMsg);
                onError?.(fullErrorMsg);
            }

        } catch (error) {
            console.error('Upload failed:', error);
            setIsProcessing(false);

            const errorMsg = error instanceof Error
                ? error.message
                : 'Unknown error';
            const fullErrorMsg = `Upload failed: ${errorMsg}`;

            setErrorMessage(fullErrorMsg);
            onError?.(fullErrorMsg);
        }
    };

    const reset = () => {
        setUploadedFiles([]);
        setIsProcessing(false);
        setExtractedData(null);
        setErrorMessage('');
    };

    return {
        uploadedFiles,
        isProcessing,
        extractedData,
        errorMessage,
        uploadFiles,
        reset,
        setErrorMessage,
    };
}
