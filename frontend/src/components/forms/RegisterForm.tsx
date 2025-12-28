import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useRegister } from '@/hooks/useAuthMutations'
import { validateRegisterForm } from '@/utils/validation'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { Alert } from '@/components/ui/Alert'

export function RegisterForm() {
  const [formData, setFormData] = useState({
    email: '',
    password: '',
    confirmPassword: '',
    full_name: '',
  })
  const [errors, setErrors] = useState<Record<string, string>>({})

  const register = useRegister()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()

    // Validate
    const validation = validateRegisterForm(formData)
    if (!validation.valid) {
      setErrors(validation.errors)
      return
    }

    // Clear errors and submit
    setErrors({})
    register.mutate({
      email: formData.email,
      password: formData.password,
      full_name: formData.full_name || undefined,
    })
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
    setFormData((prev) => ({ ...prev, [field]: value }))
  }

  // Get error message from API
  const apiError = register.error as any
  const errorMessage = apiError?.response?.data?.detail || apiError?.message || ''

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      {errorMessage && (
        <Alert
          type="error"
          message={errorMessage}
          onClose={() => register.reset()}
        />
      )}

      <Input
        label="Full Name (Optional)"
        type="text"
        id="full_name"
        value={formData.full_name}
        onChange={(e) => handleInputChange('full_name', e.target.value)}
        error={errors.full_name}
        placeholder="John Doe"
        autoComplete="name"
      />

      <Input
        label="Email"
        type="email"
        id="email"
        value={formData.email}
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
        value={formData.password}
        onChange={(e) => handleInputChange('password', e.target.value)}
        error={errors.password}
        placeholder="••••••••"
        autoComplete="new-password"
        showPasswordToggle
        required
      />

      <Input
        label="Confirm Password"
        type="password"
        id="confirmPassword"
        value={formData.confirmPassword}
        onChange={(e) => handleInputChange('confirmPassword', e.target.value)}
        error={errors.confirmPassword}
        placeholder="••••••••"
        autoComplete="new-password"
        showPasswordToggle
        required
      />

      <Button
        type="submit"
        variant="primary"
        isLoading={register.isPending}
        className="w-full"
      >
        Create Account
      </Button>

      <p className="text-center text-sm text-gray-600">
        Already have an account?{' '}
        <Link
          to="/login"
          className="text-primary-600 hover:text-primary-700 hover:underline font-medium"
        >
          Sign in
        </Link>
      </p>
    </form>
  )
}
