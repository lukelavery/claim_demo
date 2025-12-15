interface SuccessNotificationProps {
    message: string;
    show: boolean;
}

export default function SuccessNotification({ message, show }: SuccessNotificationProps) {
    if (!show) return null;

    return (
        <>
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
                    backgroundColor: '#10b981',
                    color: 'white',
                    padding: '1.25rem 1.75rem',
                    borderRadius: '0.75rem',
                    boxShadow: '0 20px 25px -5px rgba(0, 0, 0, 0.3), 0 10px 10px -5px rgba(0, 0, 0, 0.2)',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '1rem'
                }}>
                    <div style={{
                        fontSize: '2rem',
                        flexShrink: 0
                    }}>
                        ✅
                    </div>
                    <div style={{ flex: 1 }}>
                        <h3 style={{
                            fontSize: '1.125rem',
                            fontWeight: '700',
                            margin: 0
                        }}>
                            {message}
                        </h3>
                    </div>
                </div>
            </div>

            <style jsx>{`
                @keyframes slideDown {
                    0% {
                        opacity: 0;
                        transform: translateX(-50%) translateY(-2rem);
                    }
                    100% {
                        opacity: 1;
                        transform: translateX(-50%) translateY(0);
                    }
                }
            `}</style>
        </>
    );
}
