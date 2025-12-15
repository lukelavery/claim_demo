import { TabComponentProps } from '@/types/claim';
import { useState, useEffect } from 'react';
import { chronologyAPI, ChronologyEvent } from '@/lib/api';

// Helper component for individual timeline events
function TimelineEvent({ event, formatDate }: { event: ChronologyEvent; formatDate: (date: string) => string }) {
    // Get color based on event type
    const getEventColor = (eventType: string, importance: number) => {
        switch (eventType) {
            case 'incident':
                return importance >= 4 ? '#dc2626' : '#f59e0b'; // Red for high importance, amber for medium
            case 'complaint':
                return '#3b82f6'; // Blue
            case 'dismissal':
                return '#dc2626'; // Red
            case 'legal_action':
                return '#7c3aed'; // Purple
            case 'meeting':
                return '#10b981'; // Green
            case 'employment_start':
                return '#059669'; // Emerald
            default:
                return '#64748b'; // Gray
        }
    };

    // Format event type for display
    const formatEventType = (eventType: string) => {
        return eventType.split('_').map(word =>
            word.charAt(0).toUpperCase() + word.slice(1)
        ).join(' ');
    };

    const eventColor = getEventColor(event.event_type, event.importance);

    return (
        <div style={{
            position: 'relative',
            marginBottom: '2rem'
        }}>
            <div style={{
                position: 'absolute',
                left: '-2.75rem',
                top: '0.5rem',
                width: '1rem',
                height: '1rem',
                backgroundColor: eventColor,
                borderRadius: '50%',
                border: '3px solid white',
                boxShadow: `0 0 0 3px ${eventColor}`
            }}></div>
            <div style={{
                backgroundColor: 'white',
                border: '1px solid #e2e8f0',
                borderRadius: '0.5rem',
                padding: '1.5rem'
            }}>
                <div style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'flex-start',
                    marginBottom: '0.5rem'
                }}>
                    <h4 style={{
                        fontSize: '1rem',
                        fontWeight: '600',
                        color: '#1e293b',
                        margin: 0,
                        flex: 1
                    }}>
                        {event.title}
                    </h4>
                    <div style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: '0.5rem'
                    }}>
                        <span style={{
                            backgroundColor: eventColor + '20',
                            color: eventColor,
                            fontSize: '0.75rem',
                            fontWeight: '500',
                            padding: '0.25rem 0.5rem',
                            borderRadius: '0.25rem'
                        }}>
                            {formatEventType(event.event_type)}
                        </span>
                        {event.importance >= 4 && (
                            <span style={{
                                backgroundColor: '#dc2626',
                                color: 'white',
                                fontSize: '0.75rem',
                                fontWeight: '600',
                                padding: '0.25rem 0.5rem',
                                borderRadius: '0.25rem'
                            }}>
                                High Priority
                            </span>
                        )}
                    </div>
                </div>

                <p style={{
                    fontSize: '0.875rem',
                    color: '#64748b',
                    margin: '0 0 0.75rem 0'
                }}>
                    {formatDate(event.date)}
                </p>

                <p style={{
                    fontSize: '0.875rem',
                    color: '#374151',
                    margin: '0 0 1rem 0',
                    lineHeight: '1.5'
                }}>
                    {event.description}
                </p>

                {event.participants.length > 0 && (
                    <div style={{
                        borderTop: '1px solid #f1f5f9',
                        paddingTop: '0.75rem'
                    }}>
                        <p style={{
                            fontSize: '0.75rem',
                            color: '#64748b',
                            margin: '0 0 0.25rem 0',
                            fontWeight: '500'
                        }}>
                            Participants:
                        </p>
                        <div style={{
                            display: 'flex',
                            flexWrap: 'wrap',
                            gap: '0.25rem'
                        }}>
                            {event.participants.slice(0, 5).map((participant, idx) => (
                                <span
                                    key={idx}
                                    style={{
                                        backgroundColor: '#f1f5f9',
                                        color: '#475569',
                                        fontSize: '0.75rem',
                                        padding: '0.125rem 0.375rem',
                                        borderRadius: '0.25rem'
                                    }}
                                >
                                    {participant}
                                </span>
                            ))}
                            {event.participants.length > 5 && (
                                <span style={{
                                    color: '#64748b',
                                    fontSize: '0.75rem'
                                }}>
                                    +{event.participants.length - 5} more
                                </span>
                            )}
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
}

export default function ChronologyTab({ claim, formatDate, formatCaseType }: TabComponentProps) {
    const [chronologyEvents, setChronologyEvents] = useState<ChronologyEvent[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);
    const [minImportance, setMinImportance] = useState(3);
    const [summary, setSummary] = useState<any>(null);

    useEffect(() => {
        const fetchChronology = async () => {
            try {
                setLoading(true);
                setError(null);

                // Fetch both chronology and summary in parallel
                const [chronologyResponse, summaryResponse] = await Promise.all([
                    chronologyAPI.getCaseChronology(claim.case_id, minImportance),
                    chronologyAPI.getChronologySummary(claim.case_id).catch(() => null) // Don't fail if summary fails
                ]);

                setChronologyEvents(chronologyResponse.timeline);
                setSummary(summaryResponse);
            } catch (err) {
                console.error('Failed to fetch chronology:', err);
                setError(err instanceof Error ? err.message : 'Failed to load chronology');
            } finally {
                setLoading(false);
            }
        };

        if (claim.case_id) {
            fetchChronology();
        }
    }, [claim.case_id, minImportance]);
    return (
        <div>
            <div style={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'flex-start',
                marginBottom: '1.5rem'
            }}>
                <div>
                    <h2 style={{
                        fontSize: '1.5rem',
                        fontWeight: '700',
                        color: '#1e293b',
                        margin: '0 0 0.5rem 0'
                    }}>
                        Case Chronology
                    </h2>
                    {summary && (
                        <p style={{
                            fontSize: '0.875rem',
                            color: '#64748b',
                            margin: 0
                        }}>
                            {summary.summary}
                        </p>
                    )}
                </div>

                <div style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.75rem'
                }}>
                    <label style={{
                        fontSize: '0.875rem',
                        color: '#374151',
                        fontWeight: '500'
                    }}>
                        Min Importance:
                    </label>
                    <select
                        value={minImportance}
                        onChange={(e) => setMinImportance(Number(e.target.value))}
                        style={{
                            padding: '0.375rem 0.75rem',
                            border: '1px solid #d1d5db',
                            borderRadius: '0.375rem',
                            fontSize: '0.875rem',
                            backgroundColor: 'white',
                            color: '#374151'
                        }}
                    >
                        <option value={1}>All Events (1+)</option>
                        <option value={2}>Minor+ (2+)</option>
                        <option value={3}>Significant+ (3+)</option>
                        <option value={4}>Major+ (4+)</option>
                        <option value={5}>Critical Only (5)</option>
                    </select>
                </div>
            </div>

            {loading ? (
                <div style={{
                    display: 'flex',
                    justifyContent: 'center',
                    alignItems: 'center',
                    padding: '3rem',
                    color: '#64748b'
                }}>
                    <div
                        style={{
                            width: '2rem',
                            height: '2rem',
                            border: '2px solid #e2e8f0',
                            borderTop: '2px solid #3b82f6',
                            borderRadius: '50%',
                            marginRight: '0.75rem',
                            animation: 'spin 1s linear infinite'
                        }}
                    ></div>
                    <style jsx>{`
                        @keyframes spin {
                            from {
                                transform: rotate(0deg);
                            }
                            to {
                                transform: rotate(360deg);
                            }
                        }
                    `}</style>
                    Loading chronology...
                </div>
            ) : error ? (
                <div style={{
                    backgroundColor: '#fef2f2',
                    border: '1px solid #fecaca',
                    borderRadius: '0.5rem',
                    padding: '1rem',
                    color: '#dc2626'
                }}>
                    <h4 style={{ fontSize: '1rem', fontWeight: '600', margin: '0 0 0.5rem 0' }}>
                        Unable to Load Chronology
                    </h4>
                    <p style={{ fontSize: '0.875rem', margin: 0 }}>
                        {error}
                    </p>
                </div>
            ) : chronologyEvents.length === 0 ? (
                <div style={{
                    backgroundColor: '#f8fafc',
                    border: '1px solid #e2e8f0',
                    borderRadius: '0.5rem',
                    padding: '2rem',
                    textAlign: 'center',
                    color: '#64748b'
                }}>
                    <h4 style={{ fontSize: '1rem', fontWeight: '600', margin: '0 0 0.5rem 0' }}>
                        No Timeline Events Found
                    </h4>
                    <p style={{ fontSize: '0.875rem', margin: 0 }}>
                        Upload documents to this case to automatically generate a chronology of events.
                    </p>
                </div>
            ) : (
                <div style={{ position: 'relative' }}>
                    {/* Timeline */}
                    <div style={{
                        position: 'absolute',
                        left: '1rem',
                        top: '0',
                        bottom: '0',
                        width: '2px',
                        backgroundColor: '#e2e8f0'
                    }}></div>

                    {/* Timeline Items */}
                    <div style={{ paddingLeft: '3rem' }}>
                        {chronologyEvents.map((event, index) => (
                            <TimelineEvent
                                key={`${event.date}-${index}`}
                                event={event}
                                formatDate={formatDate}
                            />
                        ))}
                    </div>
                </div>
            )}
        </div>
    );
}