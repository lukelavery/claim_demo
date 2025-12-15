import type { Claim } from '@/types/claim';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export const claimsAPI = {
    async getAll(): Promise<{ claims: Claim[] }> {
        const response = await fetch(`${API_BASE_URL}/api/claims/`);
        if (!response.ok) {
            throw new Error(`Failed to load claims: ${response.statusText}`);
        }
        return response.json();
    },

    async getById(id: string): Promise<Claim> {
        const response = await fetch(`${API_BASE_URL}/api/claims/${id}`);
        if (!response.ok) {
            throw new Error(`Failed to load claim: ${response.statusText}`);
        }
        return response.json();
    },

    async create(claimData: any) {
        const response = await fetch(`${API_BASE_URL}/api/claims/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(claimData),
        });

        if (!response.ok) {
            throw new Error(`Failed to create claim: ${response.statusText}`);
        }
        return response.json();
    },
};
