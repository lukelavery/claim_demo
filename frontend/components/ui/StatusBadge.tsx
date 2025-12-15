import { getStatusStyle } from '@/lib/utils/styles';
import { formatStatusDisplay } from '@/lib/utils/formatters';

interface StatusBadgeProps {
    status: string;
}

export default function StatusBadge({ status }: StatusBadgeProps) {
    const style = getStatusStyle(status);

    return (
        <span style={{
            ...style,
            padding: '0.25rem 0.75rem',
            borderRadius: '9999px',
            fontSize: '0.75rem',
            fontWeight: '600'
        }}>
            {formatStatusDisplay(status)}
        </span>
    );
}
