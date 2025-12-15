interface DashboardHeaderProps {
    claimsCount: number;
    averageSettlement: number;
    settlementRate: number;
}

export default function DashboardHeader({
    claimsCount,
    averageSettlement,
    settlementRate
}: DashboardHeaderProps) {
    return (
        <header style={{ padding: '1.5rem 2rem' }}>
            <div style={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                marginBottom: '1.5rem'
            }}>
                <div style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '1rem'
                }}>
                    <div style={{
                        fontSize: '2rem',
                        lineHeight: 1,
                        display: 'flex',
                        alignItems: 'center'
                    }}>
                        ⚖️
                    </div>
                    <div>
                        <h1 style={{
                            fontSize: '1.75rem',
                            fontWeight: '600',
                            color: '#1e293b',
                            margin: 0,
                            lineHeight: 1.3
                        }}>
                            Employment Tribunal AI
                        </h1>
                        <p style={{
                            color: '#64748b',
                            margin: '0.25rem 0 0 0',
                            fontSize: '1rem',
                            lineHeight: 1.4
                        }}>
                            AI-Powered Employment Law Claims for English Courts
                        </p>
                    </div>
                </div>
                <div style={{
                    backgroundColor: '#f0f9ff',
                    color: '#0369a1',
                    padding: '0.5rem 1rem',
                    borderRadius: '9999px',
                    fontSize: '0.875rem',
                    fontWeight: '600'
                }}>
                    🤖 AI Active
                </div>
            </div>

            {/* Stats Cards */}
            <div style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(3, 1fr)',
                gap: '1rem'
            }}>
                {/* Active Cases Card */}
                <div style={{
                    backgroundColor: '#f8fafc',
                    padding: '1.25rem',
                    borderRadius: '0.75rem',
                    border: '1px solid #e2e8f0'
                }}>
                    <div style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: '0.75rem',
                        marginBottom: '0.5rem'
                    }}>
                        <div style={{
                            backgroundColor: '#dbeafe',
                            color: '#1e40af',
                            padding: '0.5rem',
                            borderRadius: '0.5rem',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center'
                        }}>
                            <svg width="20" height="20" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg">
                                <path d="M9 2C8.44772 2 8 2.44772 8 3C8 3.55228 8.44772 4 9 4H11C11.5523 4 12 3.55228 12 3C12 2.44772 11.5523 2 11 2H9Z" fill="currentColor" />
                                <path d="M4 5C4 3.89543 4.89543 3 6 3C6 4.65685 7.34315 6 9 6H11C12.6569 6 14 4.65685 14 3C15.1046 3 16 3.89543 16 5V16C16 17.1046 15.1046 18 14 18H6C4.89543 18 4 17.1046 4 16V5Z" fill="currentColor" />
                            </svg>
                        </div>
                        <p style={{
                            fontSize: '1.5rem',
                            fontWeight: '700',
                            color: '#1e293b',
                            margin: 0
                        }}>
                            {claimsCount}
                        </p>
                    </div>
                    <p style={{
                        color: '#64748b',
                        fontSize: '0.875rem',
                        fontWeight: '500',
                        margin: 0
                    }}>
                        Active Cases
                    </p>
                </div>

                {/* Average Settlement Card */}
                <div style={{
                    backgroundColor: '#f8fafc',
                    padding: '1.25rem',
                    borderRadius: '0.75rem',
                    border: '1px solid #e2e8f0'
                }}>
                    <div style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: '0.75rem',
                        marginBottom: '0.5rem'
                    }}>
                        <div style={{
                            backgroundColor: '#dcfce7',
                            color: '#15803d',
                            padding: '0.5rem',
                            borderRadius: '0.5rem',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center'
                        }}>
                            <svg width="20" height="20" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg">
                                <path d="M8.43338 7.41784C8.58818 7.31464 8.77939 7.2224 9 7.15101L9.00001 8.84899C8.77939 8.7776 8.58818 8.68536 8.43338 8.58216C8.06927 8.33942 8 8.1139 8 8C8 7.8861 8.06927 7.66058 8.43338 7.41784Z" fill="currentColor" />
                                <path d="M11 12.849L11 11.151C11.2206 11.2224 11.4118 11.3146 11.5666 11.4178C11.9308 11.6606 12 11.8861 12 12C12 12.1139 11.9308 12.3394 11.5666 12.5822C11.4118 12.6854 11.2206 12.7776 11 12.849Z" fill="currentColor" />
                                <path fillRule="evenodd" clipRule="evenodd" d="M10 18C14.4183 18 18 14.4183 18 10C18 5.58172 14.4183 2 10 2C5.58172 2 2 5.58172 2 10C2 14.4183 5.58172 18 10 18ZM11 5C11 4.44772 10.5523 4 10 4C9.44772 4 9 4.44772 9 5V5.09199C8.3784 5.20873 7.80348 5.43407 7.32398 5.75374C6.6023 6.23485 6 7.00933 6 8C6 8.99067 6.6023 9.76515 7.32398 10.2463C7.80348 10.5659 8.37841 10.7913 9.00001 10.908L9.00002 12.8492C8.60902 12.7223 8.31917 12.5319 8.15667 12.3446C7.79471 11.9275 7.16313 11.8827 6.74599 12.2447C6.32885 12.6067 6.28411 13.2382 6.64607 13.6554C7.20855 14.3036 8.05956 14.7308 9 14.9076L9 15C9 15.5523 9.44772 16 10 16C10.5523 16 11 15.5523 11 15L11 14.908C11.6216 14.7913 12.1965 14.5659 12.676 14.2463C13.3977 13.7651 14 12.9907 14 12C14 11.0093 13.3977 10.2348 12.676 9.75373C12.1965 9.43407 11.6216 9.20873 11 9.09199L11 7.15075C11.391 7.27771 11.6808 7.4681 11.8434 7.65538C12.2053 8.07252 12.8369 8.11726 13.254 7.7553C13.6712 7.39335 13.7159 6.76176 13.354 6.34462C12.7915 5.69637 11.9405 5.26915 11 5.09236V5Z" fill="currentColor" />
                            </svg>
                        </div>
                        <p style={{
                            fontSize: '1.5rem',
                            fontWeight: '700',
                            color: '#1e293b',
                            margin: 0
                        }}>
                            £{averageSettlement.toLocaleString()}
                        </p>
                    </div>
                    <p style={{
                        color: '#64748b',
                        fontSize: '0.875rem',
                        fontWeight: '500',
                        margin: 0
                    }}>
                        Avg Settlement
                    </p>
                </div>

                {/* Success Rate Card */}
                <div style={{
                    backgroundColor: '#f8fafc',
                    padding: '1.25rem',
                    borderRadius: '0.75rem',
                    border: '1px solid #e2e8f0'
                }}>
                    <div style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: '0.75rem',
                        marginBottom: '0.5rem'
                    }}>
                        <div style={{
                            backgroundColor: '#fef3c7',
                            color: '#a16207',
                            padding: '0.5rem',
                            borderRadius: '0.5rem',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center'
                        }}>
                            <svg width="20" height="20" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg">
                                <path fillRule="evenodd" clipRule="evenodd" d="M6.26701 2.5679C7.65934 1.78164 9.30622 1.5 11 1.5C12.6938 1.5 14.3407 1.78164 15.733 2.5679C17.1018 3.34207 18.1579 4.39815 18.9321 5.76701C19.7184 7.15934 20 8.80622 20 10.5C20 12.1938 19.7184 13.8407 18.9321 15.233C18.1579 16.6018 17.1018 17.6579 15.733 18.4321C14.3407 19.2184 12.6938 19.5 11 19.5C9.30622 19.5 7.65934 19.2184 6.26701 18.4321C4.89815 17.6579 3.84207 16.6018 3.0679 15.233C2.28164 13.8407 2 12.1938 2 10.5C2 8.80622 2.28164 7.15934 3.0679 5.76701C3.84207 4.39815 4.89815 3.34207 6.26701 2.5679ZM14.7071 8.70711C15.0976 8.31658 15.0976 7.68342 14.7071 7.29289C14.3166 6.90237 13.6834 6.90237 13.2929 7.29289L9 11.5858L7.70711 10.2929C7.31658 9.90237 6.68342 9.90237 6.29289 10.2929C5.90237 10.6834 5.90237 11.3166 6.29289 11.7071L8.29289 13.7071C8.68342 14.0976 9.31658 14.0976 9.70711 13.7071L14.7071 8.70711Z" fill="currentColor" />
                            </svg>
                        </div>
                        <p style={{
                            fontSize: '1.5rem',
                            fontWeight: '700',
                            color: '#1e293b',
                            margin: 0
                        }}>
                            {settlementRate}%
                        </p>
                    </div>
                    <p style={{
                        color: '#64748b',
                        fontSize: '0.875rem',
                        fontWeight: '500',
                        margin: 0
                    }}>
                        Settlement Rate
                    </p>
                </div>
            </div>
        </header>
    );
}
