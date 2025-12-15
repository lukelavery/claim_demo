import { useState, useEffect } from 'react';
import { claimsAPI } from '@/lib/api/claims';
import type { Claim } from '@/types/claim';

export function useClaims() {
    const [claims, setClaims] = useState<Claim[]>([]);
    const [isLoading, setIsLoading] = useState(true);
    const [error, setError] = useState<Error | null>(null);

    const loadClaims = async () => {
        try {
            setIsLoading(true);
            setError(null);
            const data = await claimsAPI.getAll();
            setClaims(data.claims);
            console.log('✅ Loaded claims from database:', data.claims);
        } catch (err) {
            console.error('Error loading claims:', err);
            setError(err instanceof Error ? err : new Error('Failed to load claims'));
        } finally {
            setIsLoading(false);
        }
    };

    useEffect(() => {
        loadClaims();
    }, []);

    return {
        claims,
        isLoading,
        error,
        refetch: loadClaims,
    };
}
