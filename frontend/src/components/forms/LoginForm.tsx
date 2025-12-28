import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useLogin } from '@/hooks/useAuthMutations'
import { validateLoginForm } from '@/utils/validation'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { Alert } from '@/components/ui/Alert'

export function LoginForm() {
  const navigate = useNavigate()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [errors, setErrors] = useState<Record<string, string>>({})

  const login = useLogin()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()

    // Validate
    const validation = validateLoginForm({ email, password })
    if (!validation.valid) {
      setErrors(validation.errors)
      return
    }

    // Clear errors and submit
    setErrors({})
    login.mutate({ email, password })
  }

  const handleInputChange = (field: string, value: string) => {
    // Clear error for this field when user starts typing
    if (errors[field]) {
      setErrors((prev) => {
        const newErrors = { ...prev }
        delete newErrors[field]
        return newErrors
      })
    }
    if (field === 'email') setEmail(value)
    if (field === 'password') setPassword(value)
  }

  // Get error message from API
  const apiError = login.error as any
  const errorMessage = apiError?.response?.data?.detail || apiError?.message || ''

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      {errorMessage && (
        <Alert
          type="error"
          message={errorMessage}
          onClose={() => login.reset()}
        />
      )}

      <Input
        label="Email"
        type="email"
        id="email"
        value={email}
        onChange={(e) => handleInputChange('email', e.target.value)}
        error={errors.email}
        placeholder="you@example.com"
        autoComplete="email"
        required
      />

      <Input
        label="Password"
        type="password"
        id="password"
        value={password}
        onChange={(e) => handleInputChange('password', e.target.value)}
        error={errors.password}
        placeholder="••••••••"
        autoComplete="current-password"
        showPasswordToggle
        required
      />

      <Button
        type="submit"
        variant="primary"
        isLoading={login.isPending}
        className="w-full"
      >
        Sign In
      </Button>

      <p className="text-center text-sm text-gray-600">
        Don't have an account?{' '}
        <Link
          to="/register"
          className="text-primary-600 hover:text-primary-700 hover:underline font-medium"
        >
          Sign up
        </Link>
      </p>
    </form>
  )
}
