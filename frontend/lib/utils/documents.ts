export interface DocumentConfig {
    id: string;
    icon: string;
    title: string;
    description: string;
    buttonText: string;
    buttonColor: string;
    isDisabled: boolean;
    isPriority: boolean;
}

export const documentConfigs: DocumentConfig[] = [
    // Priority Documents (shown first)
    {
        id: 'response-form',
        icon: '📋',
        title: 'Response Form (ET3)',
        description: 'Generate a formal ET3 response form for the Employment Tribunal.',
        buttonText: 'Generate Response Form',
        buttonColor: '#0891b2',
        isDisabled: false,
        isPriority: true
    },
    {
        id: 'grounds-resistance',
        icon: '🛡️',
        title: 'Grounds of Resistance',
        description: 'Create detailed grounds of resistance outlining the respondent\'s defense.',
        buttonText: 'Generate Grounds',
        buttonColor: '#dc2626',
        isDisabled: false,
        isPriority: true
    },
    {
        id: 'court-bundle',
        icon: '📁',
        title: 'Court Bundle',
        description: 'Compile and organize all case documents into a structured court bundle.',
        buttonText: 'Generate Bundle',
        buttonColor: '#7c3aed',
        isDisabled: false,
        isPriority: true
    },
    // Future Features (disabled)
    {
        id: 'witness-statement',
        icon: '📝',
        title: 'Witness Statement',
        description: 'Generate a comprehensive witness statement based on case facts and uploaded documents.',
        buttonText: 'Coming Soon',
        buttonColor: '#cbd5e1',
        isDisabled: true,
        isPriority: false
    },
    {
        id: 'response-letter',
        icon: '📨',
        title: 'Response Letter',
        description: 'Create a formal response letter to the tribunal or opposing party.',
        buttonText: 'Coming Soon',
        buttonColor: '#cbd5e1',
        isDisabled: true,
        isPriority: false
    },
    {
        id: 'settlement-proposal',
        icon: '💰',
        title: 'Settlement Proposal',
        description: 'Generate a settlement proposal based on case strength and compensation estimates.',
        buttonText: 'Coming Soon',
        buttonColor: '#cbd5e1',
        isDisabled: true,
        isPriority: false
    },
    {
        id: 'legal-brief',
        icon: '⚖️',
        title: 'Legal Brief',
        description: 'Create a detailed legal brief with case law references and legal arguments.',
        buttonText: 'Coming Soon',
        buttonColor: '#cbd5e1',
        isDisabled: true,
        isPriority: false
    },
    {
        id: 'case-summary',
        icon: '📊',
        title: 'Case Summary Report',
        description: 'Generate a comprehensive case summary report for internal review.',
        buttonText: 'Coming Soon',
        buttonColor: '#cbd5e1',
        isDisabled: true,
        isPriority: false
    },
    {
        id: 'timeline-report',
        icon: '📅',
        title: 'Timeline Report',
        description: 'Generate a detailed timeline of events based on case documents and facts.',
        buttonText: 'Coming Soon',
        buttonColor: '#cbd5e1',
        isDisabled: true,
        isPriority: false
    }
];

export const getPriorityDocuments = () =>
    documentConfigs.filter(doc => doc.isPriority);

export const getFutureDocuments = () =>
    documentConfigs.filter(doc => !doc.isPriority);