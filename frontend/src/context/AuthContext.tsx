import { createContext, useContext, useState, useEffect, ReactNode, useCallback } from 'react'
import type { User } from '@/types'
import { authService } from '@/services/auth'

interface AuthContextType {
  user: User | null
  isLoading: boolean
  isAuthenticated: boolean
  login: (email: string, password: string) => Promise<void>
  register: (email: string, password: string, full_name?: string) => Promise<void>
  logout: () => void
  refreshUser: () => Promise<void>
}

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [isLoading, setIsLoading] = useState(true)

  const refreshUser = useCallback(async () => {
    try {
      const userData = await authService.getCurrentUser()
      setUser(userData)
    } catch {
      authService.clearTokens()
      setUser(null)
    }
  }, [])

  useEffect(() => {
    const init = async () => {
      const token = authService.getToken()
      if (token) {
        await refreshUser()
      }
      setIsLoading(false)
    }
    init()
  }, [refreshUser])

  const login = async (email: string, password: string) => {
    await authService.login(email, password)
    await refreshUser()
  }

  const register = async (email: string, password: string, full_name?: string) => {
    await authService.register({ email, password, full_name })
    await refreshUser()
  }

  const logout = () => {
    authService.clearTokens()
    setUser(null)
    window.location.href = '/login'
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        isLoading,
        isAuthenticated: !!user,
        login,
        logout,
        register,
        refreshUser,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider')
  }
  return context
}
