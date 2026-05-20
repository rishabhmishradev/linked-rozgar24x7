import { useState, useEffect, createContext, useContext, ReactNode } from 'react';
import { supabase } from '@/lib/dummySupabase';
import { getDashboardSession, loginDashboard, logoutDashboard } from '@/lib/api';
import { getCompanyByLoginEmail, mockCompanies } from '@/lib/mockImproveData';

interface CompanyAuthContextType {
  companyId: string | null;
  companyName: string | null;
  login: (email: string, password: string) => Promise<{ success: boolean; error?: string }>;
  logout: () => void;
  isLoading: boolean;
}

const CompanyAuthContext = createContext<CompanyAuthContextType | undefined>(undefined);

function shouldUseBackendCompanyAuth(companyId: string | null) {
  if (!companyId) return false;
  const company = mockCompanies.find((entry) => entry.id === companyId);
  return company?.slug === 'krutanic';
}

export function CompanyAuthProvider({ children }: { children: ReactNode }) {
  const [companyId, setCompanyId] = useState<string | null>(null);
  const [companyName, setCompanyName] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let active = true;

    const restoreSession = async () => {
      // Load from localStorage on mount (mocking session persistence)
      const storedAuth = localStorage.getItem('companyAuthSession');
      let storedSession: { id: string; name: string } | null = null;
      if (storedAuth) {
        try {
          storedSession = JSON.parse(storedAuth);
        } catch (e) {
          localStorage.removeItem('companyAuthSession');
        }
      }

      try {
        const backendSession = await getDashboardSession();
        if (!active) return;
        if (backendSession.authenticated && backendSession.email) {
          const backendCompany = await getCompanyByLoginEmail(backendSession.email);
          if (!active) return;
          if (backendCompany && backendCompany.slug === 'krutanic') {
            const sessionData = { id: backendCompany.id, name: backendCompany.name };
            setCompanyId(sessionData.id);
            setCompanyName(sessionData.name);
            localStorage.setItem('companyAuthSession', JSON.stringify(sessionData));
            setIsLoading(false);
            return;
          }
        }
      } catch (e) {
        // Ignore backend session check failures and fall back to local behavior.
      }

      if (storedSession && !shouldUseBackendCompanyAuth(storedSession.id)) {
        setCompanyId(storedSession.id);
        setCompanyName(storedSession.name);
      } else if (storedSession) {
        localStorage.removeItem('companyAuthSession');
      }
      setIsLoading(false);
    };

    void restoreSession();

    return () => {
      active = false;
    };
  }, []);

  const login = async (email: string, password: string) => {
    setIsLoading(true);
    try {
      const company = await getCompanyByLoginEmail(email);
      if (company?.slug === 'krutanic') {
        const session = await loginDashboard(email, password);
        if (!session.authenticated) {
          setIsLoading(false);
          return { success: false, error: 'Invalid email or password.' };
        }

        const sessionData = {
          id: company.id,
          name: company.name
        };

        setCompanyId(sessionData.id);
        setCompanyName(sessionData.name);
        localStorage.setItem('companyAuthSession', JSON.stringify(sessionData));
        setIsLoading(false);
        return { success: true };
      }

      const { data, error } = await supabase.auth.signInWithPassword({
        email,
        password
      });

      if (error || !data.user) {
        setIsLoading(false);
        return { success: false, error: error?.message || 'Invalid email or password.' };
      }
      
      const sessionData = {
        id: data.user.user_metadata.companyId,
        name: data.user.user_metadata.companyName
      };

      setCompanyId(sessionData.id);
      setCompanyName(sessionData.name);
      localStorage.setItem('companyAuthSession', JSON.stringify(sessionData));
      
      setIsLoading(false);
      return { success: true };
    } catch (e) {
      setIsLoading(false);
      return { success: false, error: 'Failed to login' };
    }
  };

  const logout = async () => {
    if (shouldUseBackendCompanyAuth(companyId)) {
      await logoutDashboard();
    } else {
      await supabase.auth.signOut();
    }
    setCompanyId(null);
    setCompanyName(null);
    localStorage.removeItem('companyAuthSession');
  };

  return (
    <CompanyAuthContext.Provider value={{ companyId, companyName, login, logout, isLoading }}>
      {children}
    </CompanyAuthContext.Provider>
  );
}

export function useCompanyAuth() {
  const context = useContext(CompanyAuthContext);
  if (context === undefined) {
    throw new Error('useCompanyAuth must be used within a CompanyAuthProvider');
  }
  return context;
}
