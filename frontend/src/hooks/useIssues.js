import { useQuery } from '@tanstack/react-query';
import { useAuth } from '../context/AuthContext';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:9090';
const PAGE_SIZE = 50;

export function useIssues({ projectKey = '', account = '', page = 1 } = {}) {
  const { token } = useAuth();

  return useQuery({
    queryKey: ['issues', projectKey, account, page],
    queryFn: async () => {
      const params = new URLSearchParams();
      if (projectKey) params.set('project_key', projectKey);
      if (account) params.set('account', account);
      params.set('page', String(page));
      params.set('page_size', String(PAGE_SIZE));

      const url = `${API_URL}/api/issues${params.toString() ? `?${params}` : ''}`;

      const response = await fetch(url, {
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        throw new Error('Falha ao carregar chamados');
      }

      return response.json();
    },
    enabled: !!token,
    staleTime: 30_000,
  });
}
