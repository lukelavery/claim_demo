import { useRouter } from 'next/navigation';

export function useClaimActions(claimId: number, clientName: string) {
    const router = useRouter();

    const deleteClaim = async () => {
        if (!confirm(`Are you sure you want to delete claim #${claimId} (${clientName})? This action cannot be undone.`)) {
            return false;
        }

        try {
            const response = await fetch(`http://localhost:8000/api/claims/${claimId}`, {
                method: 'DELETE'
            });

            if (response.ok) {
                console.log(`✅ Deleted claim #${claimId}`);
                router.push('/');
                return true;
            } else {
                const errorData = await response.json();
                alert(`Failed to delete claim: ${errorData.detail || 'Unknown error'}`);
                return false;
            }
        } catch (error) {
            console.error('Error deleting claim:', error);
            alert('Failed to delete claim. Please try again.');
            return false;
        }
    };

    return {
        deleteClaim,
    };
}
