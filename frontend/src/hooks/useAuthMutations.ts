import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import { useAuth } from './useAuth'
import { authService } from '@/services/auth'

/**
 * Hook for login mutation with automatic redirect.
 */
export function useLogin() {
  const navigate = useNavigate()
  const { refreshUser } = useAuth()
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({ email, password }: { email: string; password: string }) =>
      authService.login(email, password),
    onSuccess: async () => {
      await refreshUser()
      queryClient.clear()
      navigate('/dashboard', { replace: true })
    },
  })
}

/**
 * Hook for register mutation with automatic redirect.
 */
export function useRegister() {
  const navigate = useNavigate()
  const { refreshUser } = useAuth()
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (data: { email: string; password: string; full_name?: string }) =>
      authService.register(data.email, data.password, data.full_name),
    onSuccess: async () => {
      await refreshUser()
      queryClient.clear()
      navigate('/dashboard', { replace: true })
    },
  })
}
