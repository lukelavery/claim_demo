interface ClaimsTableHeaderProps {
    onCreateClaim: () => void;
}

export default function ClaimsTableHeader({ onCreateClaim }: ClaimsTableHeaderProps) {
    return (
        <div style={{
            padding: '1.5rem',
            borderBottom: '1px solid #e2e8f0',
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center'
        }}>
            <div>
                <h2 style={{
                    fontSize: '1.25rem',
                    fontWeight: '600',
                    color: '#1e293b',
                    margin: 0
                }}>
                    Active Employment Claims
                </h2>
            </div>
            <button
                onClick={(e) => {
                    e.stopPropagation();
                    onCreateClaim();
                }}
                style={{
                    backgroundColor: '#1f70f3ff',
                    color: 'white',
                    fontWeight: '600',
                    padding: '0.75rem 1.5rem',
                    borderRadius: '0.75rem',
                    border: 'none',
                    cursor: 'pointer',
                    display: 'inline-flex',
                    alignItems: 'center',
                    gap: '0.5rem',
                    fontSize: '0.875rem',
                    transition: 'background-color 0.2s',
                    whiteSpace: 'nowrap'
                }}
                onMouseEnter={(e) => e.currentTarget.style.backgroundColor = '#2563eb'}
                onMouseLeave={(e) => e.currentTarget.style.backgroundColor = '#1f70f3ff'}
            >
                <svg
                    width="25"
                    height="25"
                    viewBox="0 0 20 20"
                    fill="none"
                    xmlns="http://www.w3.org/2000/svg"
                    style={{ flexShrink: 0 }}
                >
                    <path
                        d="M10 4V16M4 10H16"
                        stroke="currentColor"
                        strokeWidth="2"
                        strokeLinecap="round"
                        strokeLinejoin="round"
                    />
                </svg>
                Create New Claim
            </button>
        </div>
    );
}
