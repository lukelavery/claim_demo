import { getConfidenceColor } from '@/lib/utils/styles';

interface ConfidenceCircleProps {
    confidence: number;
    displayText: string;
}

export default function ConfidenceCircle({ confidence, displayText }: ConfidenceCircleProps) {
    const color = getConfidenceColor(confidence);
    const circumference = 2 * Math.PI * 20;
    const strokeDashoffset = circumference * (1 - confidence);

    return (
        <div style={{
            position: 'relative',
            width: '48px',
            height: '48px',
            display: 'inline-flex',
            alignItems: 'center',
            justifyContent: 'center'
        }}>
            <svg width="48" height="48" style={{ transform: 'rotate(-90deg)' }}>
                {/* Background circle */}
                <circle
                    cx="24"
                    cy="24"
                    r="20"
                    fill="none"
                    stroke="#e5e7eb"
                    strokeWidth="4"
                />
                {/* Progress circle */}
                <circle
                    cx="24"
                    cy="24"
                    r="20"
                    fill="none"
                    stroke={color}
                    strokeWidth="4"
                    strokeDasharray={circumference}
                    strokeDashoffset={strokeDashoffset}
                    strokeLinecap="round"
                />
            </svg>
            <div style={{
                position: 'absolute',
                fontSize: '0.75rem',
                fontWeight: '700',
                color
            }}>
                {displayText}
            </div>
        </div>
    );
}
