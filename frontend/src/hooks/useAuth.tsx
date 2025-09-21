'use client';

import React, { useState, useEffect, useCallback, createContext, useContext } from 'react';
import { useRouter } from 'next/navigation';
import { toast } from 'react-hot-toast';
import { authApi, TokenManager } from '@/lib/api';
import { User, LoginCredentials, RegisterData, AuthTokens } from '@/types';

interface AuthContextType {
  user: User | null;
  isLoading: boolean;
  isAuthenticated: boolean;
  login: (credentials: LoginCredentials) => Promise<void>;
  register: (userData: RegisterData) => Promise<void>;
  logout: () => Promise<void>;
  updateProfile: (data: Partial<User>) => Promise<void>;
  refreshUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}

export function useAuthProvider() {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const router = useRouter();

  const isAuthenticated = !!user;

  // Initialize auth state
  useEffect(() => {
    initializeAuth();
  }, []);

  const initializeAuth = useCallback(async () => {
    try {
      const token = TokenManager.getAccessToken();
      
      if (token && !TokenManager.isTokenExpired(token)) {
        await fetchUser();
      } else {
        TokenManager.clearTokens();
      }
    } catch (error) {
      console.error('Auth initialization error:', error);
      TokenManager.clearTokens();
    } finally {
      setIsLoading(false);
    }
  }, []);

  const fetchUser = useCallback(async () => {
    try {
      const response = await authApi.getProfile();
      if (response.data) {
        setUser(response.data);
      }
    } catch (error) {
      console.error('Failed to fetch user:', error);
      TokenManager.clearTokens();
      setUser(null);
    }
  }, []);

  const login = useCallback(async (credentials: LoginCredentials) => {
    try {
      setIsLoading(true);
      const response = await authApi.login(credentials);
      
      if (response.tokens) {
        TokenManager.setTokens(response.tokens);
        setUser(response.user);
        
        toast.success('Login successful!');
        
        // Redirect based on user role
        const redirectPath = getRedirectPath(response.user.role);
        router.push(redirectPath);
      }
    } catch (error: any) {
      console.error('Login error:', error);
      throw error;
    } finally {
      setIsLoading(false);
    }
  }, [router]);

  const register = useCallback(async (userData: RegisterData) => {
    try {
      setIsLoading(true);
      const response = await authApi.register(userData);
      
      if (response.tokens) {
        TokenManager.setTokens(response.tokens);
        setUser(response.user);
        
        toast.success('Registration successful! Welcome to Blood Test Management System.');
        
        // Redirect to patient dashboard for new registrations
        router.push('/patient/dashboard');
      }
    } catch (error: any) {
      console.error('Registration error:', error);
      throw error;
    } finally {
      setIsLoading(false);
    }
  }, [router]);

  const logout = useCallback(async () => {
    try {
      const refreshToken = TokenManager.getRefreshToken();
      
      if (refreshToken) {
        await authApi.logout(refreshToken);
      }
    } catch (error) {
      console.error('Logout error:', error);
    } finally {
      TokenManager.clearTokens();
      setUser(null);
      toast.success('Logged out successfully');
      
      // Force a page reload to ensure clean state
      window.location.href = '/';
    }
  }, []);

  const updateProfile = useCallback(async (data: Partial<User>) => {
    try {
      const response = await authApi.updateProfile(data);
      
      if (response.data) {
        setUser(response.data);
        toast.success('Profile updated successfully');
      }
    } catch (error: any) {
      console.error('Profile update error:', error);
      throw error;
    }
  }, []);

  const refreshUser = useCallback(async () => {
    if (isAuthenticated) {
      await fetchUser();
    }
  }, [isAuthenticated, fetchUser]);

  return {
    user,
    isLoading,
    isAuthenticated,
    login,
    register,
    logout,
    updateProfile,
    refreshUser,
  };
}

// Helper function to determine redirect path based on user role
function getRedirectPath(role: string): string {
  switch (role) {
    case 'admin':
      return '/admin/dashboard';
    case 'lab_staff':
      return '/staff/dashboard';
    case 'doctor':
      return '/doctor/dashboard';
    case 'patient':
    default:
      return '/patient/dashboard';
  }
}

// Auth Provider Component
export function AuthProvider({ children }: { children: React.ReactNode }) {
  const auth = useAuthProvider();

  return (
    <AuthContext.Provider value={auth}>
      {children}
    </AuthContext.Provider>
  );
}

// Higher-order component for protected routes
export function withAuth<P extends object>(
  Component: React.ComponentType<P>,
  allowedRoles?: string[]
) {
  return function AuthenticatedComponent(props: P) {
    const { user, isLoading } = useAuth();
    const router = useRouter();

    useEffect(() => {
      if (!isLoading) {
        if (!user) {
          router.push('/auth/login');
          return;
        }

        if (allowedRoles && !allowedRoles.includes(user.role)) {
          toast.error('You do not have permission to access this page');
          router.push(getRedirectPath(user.role));
          return;
        }
      }
    }, [user, isLoading, router]);

    if (isLoading) {
      return (
        <div className="min-h-screen flex items-center justify-center">
          <div className="spinner-lg"></div>
        </div>
      );
    }

    if (!user) {
      return null;
    }

    if (allowedRoles && !allowedRoles.includes(user.role)) {
      return null;
    }

    return <Component {...props} />;
  };
}

// Hook for role-based access control
export function useRole() {
  const { user } = useAuth();

  return {
    isAdmin: user?.role === 'admin',
    isLabStaff: user?.role === 'lab_staff',
    isDoctor: user?.role === 'doctor',
    isPatient: user?.role === 'patient',
    hasRole: (roles: string[]) => user ? roles.includes(user.role) : false,
    canAccess: (requiredRoles: string[]) => {
      if (!user) return false;
      return requiredRoles.includes(user.role);
    },
  };
}

// Hook for checking permissions
export function usePermissions() {
  const { user } = useAuth();
  const { isAdmin, isLabStaff, isDoctor, isPatient } = useRole();

  return {
    // User management permissions
    canViewAllUsers: isAdmin,
    canEditUsers: isAdmin,
    canDeleteUsers: isAdmin,

    // Test management permissions
    canCreateTests: isAdmin,
    canEditTests: isAdmin,
    canDeleteTests: isAdmin,
    canViewAllBookings: isAdmin || isLabStaff,
    canProcessBookings: isAdmin || isLabStaff,

    // Result management permissions
    canAddResults: isLabStaff || isDoctor,
    canVerifyResults: isDoctor,
    canViewAllResults: isAdmin || isLabStaff || isDoctor,

    // Report permissions
    canGenerateReports: isAdmin || isLabStaff || isDoctor,
    canViewAllReports: isAdmin,

    // Payment permissions
    canViewAllPayments: isAdmin,
    canProcessRefunds: isAdmin,
    canManageDiscounts: isAdmin,

    // Notification permissions
    canSendNotifications: isAdmin || isLabStaff,
    canManageTemplates: isAdmin,

    // System permissions
    canAccessAdminPanel: isAdmin,
    canViewAnalytics: isAdmin || isLabStaff,
    canManageSettings: isAdmin,
  };
}
