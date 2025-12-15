interface DocumentCardProps {
    icon: string;
    title: string;
    description: string;
    buttonText: string;
    buttonColor: string;
    isDisabled?: boolean;
    isLoading?: boolean;
    onClick?: () => void;
}

export default function DocumentCard({
    icon,
    title,
    description,
    buttonText,
    buttonColor,
    isDisabled = false,
    isLoading = false,
    onClick
}: DocumentCardProps) {
    const cardStyle = {
        backgroundColor: isDisabled ? '#f1f5f9' : '#f8fafc',
        border: isDisabled ? '1px solid #cbd5e1' : '1px solid #e2e8f0',
        borderRadius: '1rem',
        padding: '1.5rem',
        textAlign: 'center' as const,
        opacity: isDisabled ? '0.6' : '1'
    };

    const iconStyle = {
        fontSize: '2.5rem',
        marginBottom: '1rem',
        filter: isDisabled ? 'grayscale(1)' : 'none'
    };

    const titleStyle = {
        fontSize: '1.125rem',
        fontWeight: '600',
        color: isDisabled ? '#64748b' : '#1e293b',
        margin: '0 0 0.75rem 0'
    };

    const descriptionStyle = {
        fontSize: '0.875rem',
        color: isDisabled ? '#94a3b8' : '#64748b',
        margin: '0 0 1rem 0',
        lineHeight: '1.5'
    };

    const buttonStyle = {
        backgroundColor: isDisabled || isLoading ? '#cbd5e1' : buttonColor,
        color: isDisabled || isLoading ? '#94a3b8' : 'white',
        border: 'none',
        padding: '0.75rem 1.5rem',
        borderRadius: '0.5rem',
        fontWeight: '600',
        cursor: isDisabled || isLoading ? 'not-allowed' : 'pointer',
        fontSize: '0.875rem',
        width: '100%'
    };

    const getButtonText = () => {
        if (isLoading) return 'Generating...';
        return buttonText;
    };

    return (
        <div style={cardStyle}>
            <div style={iconStyle}>
                {icon}
            </div>
            <h3 style={titleStyle}>
                {title}
            </h3>
            <p style={descriptionStyle}>
                {description}
            </p>
            <button
                disabled={isDisabled || isLoading}
                style={buttonStyle}
                onClick={onClick}
            >
                {getButtonText()}
            </button>
        </div>
    );
}