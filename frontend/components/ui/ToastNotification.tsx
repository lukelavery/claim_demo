interface ToastNotificationProps {
    show: boolean;
    type: 'uploading' | 'success' | 'generating' | 'generated';
    title: string;
    message?: string;
    count?: number;
}

export default function ToastNotification({ show, type, title, message, count }: ToastNotificationProps) {
    if (!show) return null;

    const getBackgroundColor = () => {
        switch (type) {
            case 'uploading':
                return '#3b82f6';
            case 'success':
            case 'generated':
                return '#10b981';
            case 'generating':
                return '#7c3aed';
            default:
                return '#3b82f6';
        }
    };

    const showSpinner = type === 'uploading' || type === 'generating';
    const showCheckmark = type === 'success' || type === 'generated';

    return (
        <div style={{
            position: 'fixed',
            top: '2rem',
            left: '50%',
            transform: 'translateX(-50%)',
            zIndex: 2000,
            animation: 'slideDown 0.4s ease-out',
            maxWidth: '500px',
            width: '90%'
        }}>
            <div style={{
                backgroundColor: getBackgroundColor(),
                color: 'white',
                padding: '1.25rem 1.75rem',
                borderRadius: '0.75rem',
                boxShadow: '0 20px 25px -5px rgba(0, 0, 0, 0.3), 0 10px 10px -5px rgba(0, 0, 0, 0.2)',
                display: 'flex',
                alignItems: 'center',
                gap: '1rem'
            }}>
                {showSpinner && (
                    <div style={{
                        width: '2rem',
                        height: '2rem',
                        border: '3px solid rgba(255, 255, 255, 0.3)',
                        borderTop: '3px solid white',
                        borderRadius: '50%',
                        animation: 'spin 1s linear infinite',
                        flexShrink: 0
                    }}></div>
                )}
                {showCheckmark && (
                    <div style={{
                        fontSize: '2rem',
                        flexShrink: 0
                    }}>
                        ✅
                    </div>
                )}
                <div style={{ flex: 1 }}>
                    <h3 style={{
                        fontSize: '1.125rem',
                        fontWeight: '700',
                        margin: 0
                    }}>
                        {title}
                    </h3>
                    {message && (
                        <p style={{
                            fontSize: '0.875rem',
                            margin: '0.25rem 0 0 0',
                            opacity: 0.9
                        }}>
                            {message}
                        </p>
                    )}
                </div>
            </div>
        </div>
    );
}
