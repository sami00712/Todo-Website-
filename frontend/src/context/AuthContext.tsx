// frontend/src/context/AuthContext.tsx
'use client';

import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { useRouter } from 'next/navigation';

interface User {
  id: string;
  email: string;
  is_verified?: boolean;
  createdAt: string;
  updatedAt: string;
}

interface AuthContextType {
  user: User | null;
  token: string | null;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, password: string, confirmPassword: string) => Promise<void>;
  logout: () => void;
  isAuthenticated: boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

interface AuthProviderProps {
  children: ReactNode;
}

export const AuthProvider: React.FC<AuthProviderProps> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const router = useRouter();

  // Check for existing token on mount
  useEffect(() => {
    const storedToken = localStorage.getItem('token');
    const storedUser = localStorage.getItem('user');

    if (storedToken) {
      setToken(storedToken);
    }

    if (storedUser) {
      try {
        const parsedUser = JSON.parse(storedUser);

        // Map the stored user data to the expected User interface format
        const mappedStoredUser: User = {
          id: parsedUser.id || parsedUser.user_id,
          email: parsedUser.email || parsedUser.username,
          is_verified: parsedUser.is_verified || parsedUser.isVerified || parsedUser.verified || false,
          // Handle both possible field name formats
          createdAt: parsedUser.created_at || parsedUser.createdAt || parsedUser.created || new Date().toISOString(),
          updatedAt: parsedUser.updated_at || parsedUser.updatedAt || parsedUser.modified || new Date().toISOString()
        };

        setUser(mappedStoredUser);
      } catch (error) {
        console.error('Error parsing stored user:', error);
        // If there's an error parsing, clear the stored user data
        localStorage.removeItem('user');
      }
    }

    setLoading(false);
  }, []);

  const login = async (email: string, password: string) => {
    try {
      const response = await fetch('/api/auth/login', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ email, password }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || data.detail || 'Login failed');
      }

      // Handle different response formats from backend
      let access_token, token_type, userData;

      if (data.data) {
        // Newer format: { success: true, data: { user, access_token, token_type } }
        access_token = data.data.access_token;
        token_type = data.data.token_type;
        userData = data.data.user;
      } else {
        // Older format: { access_token, token_type, user }
        access_token = data.access_token;
        token_type = data.token_type;
        userData = data.user;
      }

      // Store token (store only the access token, the API service will add the prefix)
      localStorage.setItem('token', access_token);

      // Store user data from the response, mapping backend field names to frontend expectations
      if (userData) {
        // Map backend field names to frontend interface
        const mappedUserData: User = {
          id: userData.id || userData.user_id,
          email: userData.email || userData.username,
          is_verified: userData.is_verified || userData.isVerified || userData.verified || false,
          createdAt: userData.created_at || userData.createdAt || userData.created || new Date().toISOString(),
          updatedAt: userData.updated_at || userData.updatedAt || userData.modified || new Date().toISOString()
        };

        localStorage.setItem('user', JSON.stringify(mappedUserData));
        setUser(mappedUserData);
      } else {
        // Fallback if user data is not provided in response
        const userObject: User = {
          id: 'temp',
          email: email,
          createdAt: new Date().toISOString(),
          updatedAt: new Date().toISOString()
        };
        localStorage.setItem('user', JSON.stringify(userObject));
        setUser(userObject);
      }

      setToken(access_token);

      router.push('/dashboard');
    } catch (error: any) {
      throw new Error(error.message || 'Login failed');
    }
  };

  const register = async (email: string, password: string, confirmPassword: string) => {
    if (password !== confirmPassword) {
      throw new Error('Passwords do not match');
    }

    try {
      const response = await fetch('/api/auth/register', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ email, password, confirm_password: confirmPassword }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || data.detail || 'Registration failed');
      }

      // Handle different response formats from backend
      let access_token, token_type, userData;

      if (data.data) {
        // Newer format: { success: true, data: { user, access_token, token_type } }
        access_token = data.data.access_token;
        token_type = data.data.token_type;
        userData = data.data.user;
      } else {
        // Older format: { access_token, token_type, user }
        access_token = data.access_token;
        token_type = data.token_type;
        userData = data.user;
      }

      // Store token and user data, mapping backend field names to frontend expectations
      // Store only the access token, the API service will add the prefix

      // Map backend field names to frontend interface
      const mappedUserData: User = {
        id: userData.id || userData.user_id,
        email: userData.email || userData.username,
        is_verified: userData.is_verified || userData.isVerified || userData.verified || false,
        createdAt: userData.created_at || userData.createdAt || userData.created || new Date().toISOString(),
        updatedAt: userData.updated_at || userData.updatedAt || userData.modified || new Date().toISOString()
      };

      localStorage.setItem('token', access_token);
      localStorage.setItem('user', JSON.stringify(mappedUserData));

      setToken(access_token);
      setUser(mappedUserData);

      router.push('/dashboard');
    } catch (error: any) {
      throw new Error(error.message || 'Registration failed');
    }
  };

  const logout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    setToken(null);
    setUser(null);
    router.push('/');
  };

  const isAuthenticated = !loading && !!(token && token.trim()) && user !== null;

  const value = {
    user,
    token,
    login,
    register,
    logout,
    isAuthenticated,
  };

  if (loading) {
    return <div>Loading...</div>; // Or a spinner component
  }

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};