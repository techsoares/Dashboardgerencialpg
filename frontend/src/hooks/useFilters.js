import { useQuery } from '@tanstack/react-query';
import { useAuth } from '../context/AuthContext';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:9090';

export function useFilters() {
  const { token } = useAuth();

  return useQuery({
    queryKey: ['issue-filters'],
    queryFn: async () => {
      const response = await fetch(`${API_URL}/api/issues/filters`, {
        headers: {
          Authorization: `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        throw new Error('Falha ao carregar filtros');
      }

      return response.json();
    },
    enabled: !!token,
    staleTime: 300_000,
  });
}
