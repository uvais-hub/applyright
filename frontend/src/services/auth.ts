import api from './api'
import type { AuthTokens, LoginRequest, RegisterRequest, User } from '@/types'

export const authService = {
  /**
   * Login with email and password.
   */
  async login(email: string, password: string): Promise<void> {
    const formData = new FormData()
    formData.append('username', email)
    formData.append('password', password)

    const response = await api.post<AuthTokens>('/auth/login', formData)
    localStorage.setItem('access_token', response.data.access_token)
  },

  /**
   * Register a new user.
   */
  async register(data: RegisterRequest): Promise<void> {
    await api.post('/auth/register', data)
  },

  /**
   * Get current user info.
   */
  async getCurrentUser(): Promise<User> {
    const response = await api.get<User>('/auth/me')
    return response.data
  },

  /**
   * Clear auth tokens (logout).
   */
  clearTokens(): void {
    localStorage.removeItem('access_token')
  },

  /**
   * Get stored token.
   */
  getToken(): string | null {
    return localStorage.getItem('access_token')
  },
}
