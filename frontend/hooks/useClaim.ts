import { useState, useEffect } from 'react';

export function useClaim(claimId: string) {
    const [claim, setClaim] = useState<any | null>(null);
    const [isLoading, setIsLoading] = useState(true);
    const [error, setError] = useState<Error | null>(null);

    const loadClaim = async () => {
        try {
            setIsLoading(true);
            setError(null);
            const response = await fetch(`http://localhost:8000/api/claims/${claimId}`);
            if (response.ok) {
                const claimData = await response.json();
                setClaim(claimData);
                console.log('✅ Loaded claim details:', claimData);
            } else {
                throw new Error(`Failed to load claim: ${response.statusText}`);
            }
        } catch (err) {
            console.error('Error loading claim:', err);
            setError(err instanceof Error ? err : new Error('Unknown error'));
        } finally {
            setIsLoading(false);
        }
    };

    useEffect(() => {
        loadClaim();
    }, [claimId]);

    return {
        claim,
        isLoading,
        error,
        refetch: loadClaim,
        setClaim,
    };
}
