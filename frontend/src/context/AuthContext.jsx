/* eslint-disable react-refresh/only-export-components */
import { createContext, useContext, useState, useCallback } from 'react';

const AuthContext = createContext(null);

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:9090';
const TOKEN_KEY = 'pgmais_access_token';
const USER_KEY = 'pgmais_user';

function getStoredSession() {
  try {
    const savedToken = localStorage.getItem(TOKEN_KEY);
    const savedUser = localStorage.getItem(USER_KEY);

    if (!savedToken || !savedUser) {
      return { user: null, token: null };
    }

    return { user: JSON.parse(savedUser), token: savedToken };
  } catch {
    return { user: null, token: null };
  }
}

export function AuthProvider({ children }) {
  const [session, setSession] = useState(() => getStoredSession());
  const loading = false;

  const login = useCallback(async (googleCredential) => {
    const response = await fetch(`${API_URL}/api/auth/google`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ credential: googleCredential }),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Falha na autenticacao');
    }

    const data = await response.json();

    localStorage.setItem(TOKEN_KEY, data.access_token);
    localStorage.setItem(USER_KEY, JSON.stringify(data.user));
    setSession({ token: data.access_token, user: data.user });

    return data;
  }, []);

  const logout = useCallback(() => {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
    setSession({ user: null, token: null });
  }, []);

  const authFetch = useCallback(async (url, options = {}) => {
    const headers = {
      ...options.headers,
      'Content-Type': 'application/json',
    };
    if (session.token) {
      headers.Authorization = `Bearer ${session.token}`;
    }
    return fetch(url, { ...options, headers });
  }, [session.token]);

  const value = {
    user: session.user,
    token: session.token,
    loading,
    login,
    logout,
    authFetch,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}
