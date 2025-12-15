import { useRouter } from 'next/navigation';

interface ErrorStateProps {
    title?: string;
    message?: string;
    buttonText?: string;
}

export default function ErrorState({
    title = 'Claim Not Found',
    message = 'The requested claim could not be found.',
    buttonText = 'Back to Claims'
}: ErrorStateProps) {
    const router = useRouter();

    return (
        <div style={{
            minHeight: '100vh',
            backgroundColor: '#f8fafc',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontFamily: 'system-ui, -apple-system, sans-serif'
        }}>
            <div style={{
                backgroundColor: 'white',
                padding: '2rem',
                borderRadius: '1rem',
                boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)',
                textAlign: 'center'
            }}>
                <h2 style={{ color: '#dc2626', margin: '0 0 1rem 0' }}>{title}</h2>
                <p style={{ color: '#64748b', margin: '0 0 1rem 0' }}>{message}</p>
                <button
                    onClick={() => router.push('/')}
                    style={{
                        backgroundColor: '#3b82f6',
                        color: 'white',
                        padding: '0.75rem 1.5rem',
                        borderRadius: '0.5rem',
                        border: 'none',
                        cursor: 'pointer',
                        fontWeight: '600'
                    }}
                >
                    {buttonText}
                </button>
            </div>
        </div>
    );
}
