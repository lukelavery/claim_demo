interface DocumentUploadZoneProps {
    isUploading: boolean;
    onDrop: (e: React.DragEvent) => void;
    onFileInput: (e: React.ChangeEvent<HTMLInputElement>) => void;
}

export default function DocumentUploadZone({ isUploading, onDrop, onFileInput }: DocumentUploadZoneProps) {
    return (
        <div
            style={{
                border: '2px dashed #d1d5db',
                borderRadius: '0.75rem',
                padding: '2rem',
                textAlign: 'center',
                backgroundColor: '#f9fafb',
                cursor: 'pointer',
                marginBottom: '2rem'
            }}
            onDragOver={(e) => {
                e.preventDefault();
                e.currentTarget.style.borderColor = '#7c3aed';
                e.currentTarget.style.backgroundColor = '#faf5ff';
            }}
            onDragLeave={(e) => {
                e.currentTarget.style.borderColor = '#d1d5db';
                e.currentTarget.style.backgroundColor = '#f9fafb';
            }}
            onDrop={(e) => {
                e.preventDefault();
                e.currentTarget.style.borderColor = '#d1d5db';
                e.currentTarget.style.backgroundColor = '#f9fafb';
                onDrop(e);
            }}
            onClick={() => {
                const input = document.getElementById('fileInput') as HTMLInputElement;
                if (input) input.click();
            }}
        >
            <div style={{
                fontSize: '2.5rem',
                marginBottom: '1rem',
                color: '#9ca3af'
            }}>
                📄
            </div>
            <p style={{
                fontSize: '1.125rem',
                fontWeight: '600',
                color: '#374151',
                margin: '0 0 0.5rem 0'
            }}>
                {isUploading ? 'Uploading...' : 'Drop additional documents here or click to browse'}
            </p>
            <p style={{
                fontSize: '0.875rem',
                color: '#6b7280',
                margin: 0
            }}>
                Supports PDF, DOC, DOCX, TXT files up to 10MB
            </p>
            <input
                id="fileInput"
                type="file"
                multiple
                accept=".pdf,.doc,.docx,.txt"
                style={{ display: 'none' }}
                onChange={onFileInput}
            />
        </div>
    );
}
