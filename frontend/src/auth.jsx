import { createContext, useContext, useEffect, useMemo, useState } from 'react';
import { api } from './api.js';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api('/api/auth/me').then(setUser).catch(() => setUser(null)).finally(() => setLoading(false));
  }, []);

  async function signIn(email, password, register = false, name = '') {
    const result = await api(register ? '/api/auth/register' : '/api/auth/login', {
      method: 'POST', body: JSON.stringify(register ? { name, email, password } : { email, password }),
    });
    setUser(result.user);
    return result.user;
  }

  async function signOut() {
    try { await api('/api/auth/logout', { method: 'POST' }); } catch { /* local sign out still works */ }
    setUser(null);
  }

  const value = useMemo(() => ({ user, loading, signIn, signOut }), [user, loading]);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() { return useContext(AuthContext); }

