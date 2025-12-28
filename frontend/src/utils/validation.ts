interface ValidationResult {
  valid: boolean
  errors: string[]
}

interface FormValidationResult {
  valid: boolean
  errors: Record<string, string>
}

/**
 * Validate email format.
 */
export function validateEmail(email: string): boolean {
  if (!email) return false
  const regex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  return regex.test(email)
}

/**
 * Validate password strength.
 * Rules: min 8 characters
 */
export function validatePassword(password: string): ValidationResult {
  const errors: string[] = []

  if (!password) {
    errors.push('Password is required')
    return { valid: false, errors }
  }

  if (password.length < 8) {
    errors.push('Password must be at least 8 characters')
  }

  return { valid: errors.length === 0, errors }
}

/**
 * Validate registration form data.
 */
export function validateRegisterForm(data: {
  email: string
  password: string
  confirmPassword?: string
  full_name?: string
}): FormValidationResult {
  const errors: Record<string, string> = {}

  // Validate email
  if (!data.email) {
    errors.email = 'Email is required'
  } else if (!validateEmail(data.email)) {
    errors.email = 'Please enter a valid email address'
  }

  // Validate password
  if (!data.password) {
    errors.password = 'Password is required'
  } else {
    const passwordCheck = validatePassword(data.password)
    if (!passwordCheck.valid) {
      errors.password = passwordCheck.errors[0]
    }
  }

  // Validate confirm password
  if (data.confirmPassword !== undefined) {
    if (!data.confirmPassword) {
      errors.confirmPassword = 'Please confirm your password'
    } else if (data.password !== data.confirmPassword) {
      errors.confirmPassword = 'Passwords do not match'
    }
  }

  return { valid: Object.keys(errors).length === 0, errors }
}

/**
 * Validate login form data.
 */
export function validateLoginForm(data: {
  email: string
  password: string
}): FormValidationResult {
  const errors: Record<string, string> = {}

  if (!data.email) {
    errors.email = 'Email is required'
  } else if (!validateEmail(data.email)) {
    errors.email = 'Please enter a valid email address'
  }

  if (!data.password) {
    errors.password = 'Password is required'
  }

  return { valid: Object.keys(errors).length === 0, errors }
}
