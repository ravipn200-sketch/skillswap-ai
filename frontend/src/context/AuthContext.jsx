import { createContext, useCallback, useEffect, useMemo, useState } from 'react';
import {
  fetchCurrentUser,
  loginAccount,
  logoutAccount,
  registerAccount,
} from '../services/authService';
import { fetchProfile } from '../services/profileService';

export const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const refreshProfile = useCallback(async () => {
    try {
      const profileData = await fetchProfile();
      setProfile(profileData);
      return profileData;
    } catch {
      return null;
    }
  }, []);

  const hydrateUser = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const currentUser = await fetchCurrentUser();
      setUser(currentUser);
      const profileData = await fetchProfile().catch(() => null);
      setProfile(profileData);
    } catch (err) {
      setUser(null);
      setProfile(null);
      if (err.status !== 401) {
        setError(err.message);
      }
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    hydrateUser();
  }, [hydrateUser]);

  const login = useCallback(async (credentials) => {
    setError(null);
    const data = await loginAccount(credentials);
    setUser(data.user);
    const profileData = await fetchProfile().catch(() => null);
    setProfile(profileData);
    return { user: data.user, profile: profileData };
  }, []);

  const register = useCallback(async (payload) => {
    setError(null);
    const data = await registerAccount(payload);
    setUser(data.user);
    const profileData = await fetchProfile().catch(() => null);
    setProfile(profileData);
    return { user: data.user, profile: profileData };
  }, []);

  const logout = useCallback(async () => {
    try {
      await logoutAccount();
    } finally {
      setUser(null);
      setProfile(null);
      setError(null);
    }
  }, []);

  const updateProfileState = useCallback((nextProfile) => {
    setProfile(nextProfile);
    if (nextProfile) {
      setUser((prev) =>
        prev
          ? {
              ...prev,
              full_name: nextProfile.full_name || prev.full_name,
              profile_image:
                nextProfile.profile_image !== undefined
                  ? nextProfile.profile_image
                  : prev.profile_image,
            }
          : prev
      );
    }
  }, []);

  const value = useMemo(
    () => ({
      user,
      profile,
      onboardingCompleted: Boolean(profile?.onboarding_completed),
      isAuthenticated: Boolean(user),
      loading,
      error,
      login,
      register,
      logout,
      refreshUser: hydrateUser,
      refreshProfile,
      updateProfileState,
    }),
    [
      user,
      profile,
      loading,
      error,
      login,
      register,
      logout,
      hydrateUser,
      refreshProfile,
      updateProfileState,
    ]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
