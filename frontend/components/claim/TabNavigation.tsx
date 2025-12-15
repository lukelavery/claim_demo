interface Tab {
    id: string;
    label: string;
    icon: string;
}

interface TabNavigationProps {
    activeTab: string;
    onTabChange: (tabId: string) => void;
}

const TABS: Tab[] = [
    { id: 'details', label: 'Details', icon: '📋' },
    { id: 'documents', label: 'Documents', icon: '📄' },
    { id: 'chronology', label: 'Chronology', icon: '📅' },
    { id: 'generate', label: 'Generate', icon: '✨' }
];

export default function TabNavigation({ activeTab, onTabChange }: TabNavigationProps) {
    return (
        <div style={{
            backgroundColor: 'white',
            borderRadius: '1rem',
            boxShadow: '0 1px 3px 0 rgba(0, 0, 0, 0.1)',
            border: '1px solid #e2e8f0',
            marginBottom: '2rem'
        }}>
            <div style={{
                display: 'flex',
                borderBottom: '1px solid #e2e8f0'
            }}>
                {TABS.map((tab) => (
                    <button
                        key={tab.id}
                        onClick={() => onTabChange(tab.id)}
                        style={{
                            flex: 1,
                            padding: '1rem 1.5rem',
                            border: 'none',
                            backgroundColor: activeTab === tab.id ? '#f8fafc' : 'transparent',
                            color: activeTab === tab.id ? '#3b82f6' : '#64748b',
                            fontWeight: activeTab === tab.id ? '600' : '500',
                            borderBottom: activeTab === tab.id ? '2px solid #3b82f6' : '2px solid transparent',
                            cursor: 'pointer',
                            fontSize: '0.875rem',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            gap: '0.5rem',
                            borderRadius: activeTab === tab.id ? '1rem 1rem 0 0' : '0'
                        }}
                    >
                        <span>{tab.icon}</span>
                        {tab.label}
                    </button>
                ))}
            </div>
        </div>
    );
}
