name: "Frontend Feature 1: Authentication UI (Login/Register)"
description: |

## Purpose
Implement login and registration pages with form validation and authentication flow.

## Goal
Create user-friendly authentication pages that integrate with the backend auth API.

## Why
- **Business value**: Entry point for all users
- **Integration**: Required for protected routes
- **Problems solved**: User account creation and access

## What
Authentication UI with:
- Login page with email/password form
- Registration page with validation
- Form error handling
- Loading states
- Redirect after auth
- Protected route wrapper

### Success Criteria
- [ ] Users can register with valid data
- [ ] Users can login with correct credentials
- [ ] Form validation shows clear errors
- [ ] Loading states during API calls
- [ ] Redirect to dashboard after auth
- [ ] Protected routes redirect to login
- [ ] All tests pass

## All Needed Context

### Documentation & References
```yaml
# MUST READ
- skill: skills/frontend/SKILL.md
  why: React patterns, form handling, context usage

- file: PRPs/01-mvp-authentication.md
  why: Backend auth API endpoints, request/response formats

- url: https://react.dev/reference/react/useEffect
  why: Effect hooks for auth state

- url: https://tanstack.com/query/latest/docs/react/overview
  why: React Query for mutations
```

### Current Codebase tree
```bash
apply-right/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ui/                  # Has Button, Input, Card
│   │   │   ├── forms/               # Empty - need auth forms
│   │   │   └── ProtectedRoute.tsx   # Has basic protected route
│   │   ├── pages/
│   │   │   ├── LoginPage.tsx        # Placeholder
│   │   │   ├── RegisterPage.tsx     # Placeholder
│   │   │   └── DashboardPage.tsx    # Placeholder
│   │   ├── context/
│   │   │   └── AuthContext.tsx      # Has auth context
│   │   ├── services/
│   │   │   └── auth.ts              # Has auth service
│   │   ├── types/
│   │   │   └── index.ts             # Has auth types
│   │   └── hooks/
│   │       └── useAuth.ts           # Need to create
│   └── App.tsx                      # Has routing setup
```

### Desired Codebase tree
```bash
apply-right/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ui/
│   │   │   │   ├── Button.tsx       # Existing
│   │   │   │   ├── Input.tsx        # Existing
│   │   │   │   ├── Card.tsx         # Existing
│   │   │   │   ├── Alert.tsx        # NEW: Error/success messages
│   │   │   │   └── Spinner.tsx      # NEW: Loading indicator
│   │   │   ├── forms/
│   │   │   │   ├── LoginForm.tsx    # NEW: Login form
│   │   │   │   └── RegisterForm.tsx # NEW: Register form
│   │   │   └── layout/
│   │   │       └── Navbar.tsx       # NEW: Navigation bar
│   │   ├── pages/
│   │   │   ├── LoginPage.tsx        # Implement
│   │   │   ├── RegisterPage.tsx     # Implement
│   │   │   └── DashboardPage.tsx    # Implement with auth check
│   │   ├── hooks/
│   │   │   └── useAuthMutations.ts  # NEW: Auth mutation hooks
│   │   └── utils/
│   │       └── validation.ts        # NEW: Form validation
```

### Known Gotchas & Library Quirks
```typescript
// CRITICAL: React Query mutations need error handling
// CRITICAL: Forms must prevent default submission
// CRITICAL: Navigate after successful auth
// CRITICAL: Clear errors when user types
// CRITICAL: Disable submit button during loading
// CRITICAL: Store token in localStorage on success
// CRITICAL: Handle 401 errors gracefully
// CRITICAL: Password field must have type="password"
// CRITICAL: Email validation uses HTML5 + backend
```

## Implementation Blueprint

### Component structure

```typescript
// components/forms/LoginForm.tsx
interface LoginFormProps {
  onSuccess?: () => void
}

// components/forms/RegisterForm.tsx
interface RegisterFormProps {
  onSuccess?: () => void
}

// hooks/useAuthMutations.ts
export function useLogin() { /* React Query mutation */ }
export function useRegister() { /* React Query mutation */ }
```

### List of tasks

```yaml
Task 1: Create UI Components
CREATE frontend/src/components/ui/Alert.tsx:
  - Props: type (error/success/warning), message
  - Animated appearance
  - Dismissible option
  - Auto-dismiss after 5 seconds

CREATE frontend/src/components/ui/Spinner.tsx:
  - Simple loading spinner
  - Optional size prop
  - Center in container

Task 2: Create Form Validation Utility
CREATE frontend/src/utils/validation.ts:
  - validateEmail(email) -> boolean
  - validatePassword(password) -> {valid, errors}
  - validateRegisterForm(data) -> {valid, errors}
  - Password rules: min 8 chars, no common passwords

Task 3: Create Auth Mutation Hooks
CREATE frontend/src/hooks/useAuthMutations.ts:
  - useLogin() mutation
  - useRegister() mutation
  - onSuccess: Navigate to dashboard
  - onError: Show error alert
  - Using React Query mutations

Task 4: Create LoginForm Component
CREATE frontend/src/components/forms/LoginForm.tsx:
  - Email input with validation
  - Password input (type="password")
  - Submit button with loading state
  - Error display from API
  - "Don't have account?" link to register
  - Call useLogin() hook
  - Navigate on success

Task 5: Create RegisterForm Component
CREATE frontend/src/components/forms/RegisterForm.tsx:
  - Email input
  - Password input with show/hide toggle
  - Confirm password input
  - Full name input (optional)
  - Real-time validation
  - Submit button with loading
  - Password strength indicator (optional)
  - "Already have account?" link to login
  - Call useRegister() hook
  - Navigate on success

Task 6: Create Navbar Component
CREATE frontend/src/components/layout/Navbar.tsx:
  - Logo/brand name
  - Links to dashboard
  - Logout button (when authenticated)
  - User email display
  - Responsive mobile menu (optional for MVP)

Task 7: Implement LoginPage
UPDATE frontend/src/pages/LoginPage.tsx:
  - Use LoginForm component
  - Card layout centered on page
  - Link to register page
  - Error handling
  - Redirect if already logged in

Task 8: Implement RegisterPage
UPDATE frontend/src/pages/RegisterPage.tsx:
  - Use RegisterForm component
  - Card layout centered on page
  - Link to login page
  - Error handling
  - Redirect if already logged in

Task 9: Update DashboardPage
UPDATE frontend/src/pages/DashboardPage.tsx:
  - Show user info
  - Show logout button
  - Welcome message
  - Placeholder for resume features

Task 10: Update ProtectedRoute
UPDATE frontend/src/components/ProtectedRoute.tsx:
  - Show loading spinner
  - Redirect to login with return URL
  - Handle auth errors
  - Clear expired tokens

Task 11: Create Tests
CREATE frontend/src/components/forms/__tests__/LoginForm.test.tsx:
  - Test form renders
  - Test validation
  - Test submit with valid data
  - Test error display
  - Test loading state

CREATE frontend/src/components/forms/__tests__/RegisterForm.test.tsx:
  - Test form renders
  - Test password matching
  - Test validation errors
  - Test submit with valid data
  - Test success navigation
```

### Per task pseudocode

```typescript
// Task 1: Alert component
// components/ui/Alert.tsx
interface AlertProps {
  type: 'error' | 'success' | 'warning'
  message: string
  onClose?: () => void
}

export function Alert({ type, message, onClose }: AlertProps) {
  const colors = {
    error: 'bg-red-50 text-red-800 border-red-200',
    success: 'bg-green-50 text-green-800 border-green-200',
    warning: 'bg-yellow-50 text-yellow-800 border-yellow-200'
  }

  return (
    <div className={`p-4 rounded-lg border ${colors[type]} relative`}>
      <p className="text-sm">{message}</p>
      {onClose && (
        <button onClick={onClose} className="absolute top-2 right-2">
          ×
        </button>
      )}
    </div>
  )
}

// Task 2: Validation
// utils/validation.ts
export function validateEmail(email: string): boolean {
  const regex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  return regex.test(email)
}

export function validatePassword(password: string): {valid: boolean, errors: string[]} {
  const errors: string[] = []

  if (password.length < 8) {
    errors.push('Password must be at least 8 characters')
  }

  return { valid: errors.length === 0, errors }
}

export function validateRegisterForm(data: RegisterRequest): {valid: boolean, errors: Record<string, string>} {
  const errors: Record<string, string> = {}

  if (!validateEmail(data.email)) {
    errors.email = 'Please enter a valid email address'
  }

  const passwordCheck = validatePassword(data.password)
  if (!passwordCheck.valid) {
    errors.password = passwordCheck.errors[0]
  }

  if (data.password !== data.confirmPassword) {
    errors.confirmPassword = 'Passwords do not match'
  }

  return { valid: Object.keys(errors).length === 0, errors }
}

// Task 3: Auth mutations
// hooks/useAuthMutations.ts
import { useMutation } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import { authService } from '@/services/auth'
import { useAuth } from './useAuth'

export function useLogin() {
  const navigate = useNavigate()
  const { refreshUser } = useAuth()

  return useMutation({
    mutationFn: ({ email, password }: { email: string, password: string }) =>
      authService.login(email, password),
    onSuccess: async () => {
      await refreshUser()
      navigate('/dashboard', { replace: true })
    },
    onError: (error: any) => {
      // Error will be handled by component
      console.error('Login failed:', error)
    }
  })
}

export function useRegister() {
  const navigate = useNavigate()
  const { refreshUser } = useAuth()

  return useMutation({
    mutationFn: (data: { email: string, password: string, full_name?: string }) =>
      authService.register(data.email, data.password, data.full_name),
    onSuccess: async () => {
      await refreshUser()
      navigate('/dashboard', { replace: true })
    }
  })
}

// Task 4: LoginForm
// components/forms/LoginForm.tsx
import { useState } from 'react'
import { useLogin } from '@/hooks/useAuthMutations'
import { Input } from '@/components/ui/Input'
import { Button } from '@/components/ui/Button'
import { Alert } from '@/components/ui/Alert'
import { validateEmail } from '@/utils/validation'
import { Link } from 'react-router-dom'

export function LoginForm() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [errors, setErrors] = useState<Record<string, string>>({})

  const login = useLogin()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()

    // Validate
    const newErrors: Record<string, string> = {}
    if (!validateEmail(email)) {
      newErrors.email = 'Please enter a valid email'
    }
    if (!password) {
      newErrors.password = 'Password is required'
    }

    if (Object.keys(newErrors).length > 0) {
      setErrors(newErrors)
      return
    }

    // Clear errors and submit
    setErrors({})
    login.mutate({ email, password })
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      {login.error && (
        <Alert
          type="error"
          message={login.error.response?.data?.detail || 'Login failed'}
        />
      )}

      <Input
        label="Email"
        type="email"
        value={email}
        onChange={(e) => setEmail(e.target.value)}
        error={errors.email}
        placeholder="you@example.com"
        autoComplete="email"
      />

      <Input
        label="Password"
        type="password"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
        error={errors.password}
        placeholder="••••••••"
        autoComplete="current-password"
      />

      <Button
        type="submit"
        isLoading={login.isPending}
        className="w-full"
      >
        Sign In
      </Button>

      <p className="text-center text-sm text-gray-600">
        Don't have an account?{' '}
        <Link to="/register" className="text-primary-600 hover:underline">
          Sign up
        </Link>
      </p>
    </form>
  )
}

// Task 7: LoginPage
// pages/LoginPage.tsx
import { useEffect } from 'react'
import { useNavigate, useLocation } from 'react-router-dom'
import { useAuth } from '@/hooks/useAuth'
import { Card } from '@/components/ui/Card'
import { LoginForm } from '@/components/forms/LoginForm'

export function LoginPage() {
  const { isAuthenticated, isLoading } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()

  useEffect(() => {
    if (isAuthenticated) {
      const from = (location.state as any)?.from?.pathname || '/dashboard'
      navigate(from, { replace: true })
    }
  }, [isAuthenticated, navigate, location])

  if (isLoading) {
    return <div className="min-h-screen flex items-center justify-center">Loading...</div>
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 px-4">
      <Card className="w-full max-w-md">
        <div className="mb-6 text-center">
          <h1 className="text-2xl font-bold text-gray-900">Welcome Back</h1>
          <p className="text-gray-600">Sign in to your ApplyRight account</p>
        </div>
        <LoginForm />
      </Card>
    </div>
  )
}
```

### Integration Points
```typescript
// AuthContext already exists - extend if needed
// auth service already exists - use it
// App.tsx routing already set up

// Add to App.tsx:
{
  path: '/login',
  element: <LoginPage />
},
{
  path: '/register',
  element: <RegisterPage />
}
```

## Validation Loop

### Level 1: Type Check
```bash
cd frontend
npm run type-check
```

### Level 2: Lint
```bash
cd frontend
npm run lint
```

### Level 3: Unit Tests
```typescript
// components/forms/__tests__/LoginForm.test.tsx
import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import { QueryClient } from '@tanstack/react-query'
import { LoginForm } from '../LoginForm'

const mockNavigate = jest.fn()
jest.mock('react-router-dom', () => ({
  ...jest.requireActual('react-router-dom'),
  useNavigate: () => mockNavigate
}))

describe('LoginForm', () => {
  it('renders login form', () => {
    render(<LoginForm />)
    expect(screen.getByLabelText('Email')).toBeInTheDocument()
    expect(screen.getByLabelText('Password')).toBeInTheDocument()
  })

  it('shows validation errors for empty fields', async () => {
    render(<LoginForm />)
    fireEvent.click(screen.getByText('Sign In'))
    await waitFor(() => {
      expect(screen.getByText('Please enter a valid email')).toBeInTheDocument()
    })
  })

  it('submits form with valid data', async () => {
    render(<LoginForm />)
    fireEvent.change(screen.getByLabelText('Email'), {
      target: { value: 'test@example.com' }
    })
    fireEvent.change(screen.getByLabelText('Password'), {
      target: { value: 'password123' }
    })
    fireEvent.click(screen.getByText('Sign In'))
    // Assert mutation was called
  })
})
```

```bash
cd frontend
npm test
```

### Level 3: Integration Test
```bash
# Start dev server
cd frontend
npm run dev

# Navigate to http://localhost:5173/login

# Test:
# 1. Page loads with form
# 2. Validation works for empty fields
# 3. Invalid email shows error
# 4. Can navigate to register
# 5. Login with wrong credentials shows error
# 6. Login with correct credentials redirects to dashboard
```

## Final Validation Checklist
- [ ] Type check passes: `npm run type-check`
- [ ] Lint passes: `npm run lint`
- [ ] Tests pass: `npm test`
- [ ] Login page renders correctly
- [ ] Register page renders correctly
- [ ] Form validation works
- [ ] Login with correct credentials works
- [ ] Login with wrong credentials shows error
- [ ] Registration with valid data works
- [ ] Registration with duplicate email shows error
- [ ] Redirect after successful auth
- [ ] Protected routes redirect to login
- [ ] Loading states show during API calls
- [ ] Errors display clearly

---

## Anti-Patterns to Avoid
- ❌ Don't store passwords in state longer than needed
- ❌ Don't show password in URL or logs
- ❌ Don't forget to clear errors on input change
- ❌ Don't allow form submission during loading
- ❌ Don't forget autoComplete attributes
- ❌ Don't hardcode redirect URLs
- ❌ Don't swallow API errors - show them to users
- ❌ Don't forget to set token type in localStorage

## Confidence Score: 9/10

High confidence due to:
- Standard React patterns
- Clear auth flow
- Well-defined components
- Similar implementations widely documented
