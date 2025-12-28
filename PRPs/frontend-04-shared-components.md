name: "Frontend Feature 4: Shared UI Components Library"
description: |

## Purpose
Create a comprehensive library of reusable UI components following the established design system.

## Goal
Build a complete set of UI components that can be used across all pages.

## Why
- **Business value**: Consistent design across the app
- **Integration**: All pages use these components
- **Problems solved**: Reusable code, consistent styling

## What
Component library with:
- Form components (TextArea, Select, Checkbox)
- Feedback components (Toast, Modal, Loading)
- Navigation components (Tabs, Breadcrumbs)
- Data display (Table, Badge, Avatar)
- Layout components (Container, Grid)

### Success Criteria
- [ ] All components are reusable
- [ ] Components follow design system
- [ ] Components are well-typed
- [ ] Components have proper accessibility
- [ ] Components are documented
- [ ] All tests pass

## All Needed Context

### Documentation & References
```yaml
# MUST READ
- skill: skills/frontend/SKILL.md
  why: Component patterns, TypeScript patterns

- url: https://ui.shadcn.com/
  why: Component inspiration (we're building similar)

- url: https://headlessui.com/
  why: Accessible component patterns

- url: https://www.radix-ui.com/
  why: Primitive component patterns
```

### Current Codebase tree
```bash
apply-right/
├── frontend/
│   ├── src/
│   │   └── components/
│   │       └── ui/                  # Has Button, Input, Card
```

### Desired Codebase tree
```bash
apply-right/
├── frontend/
│   ├── src/
│   │   └── components/
│   │       ├── ui/
│   │       │   ├── Button.tsx       # Existing - expand variants
│   │       │   ├── Input.tsx        # Existing
│   │       │   ├── Card.tsx         # Existing
│   │       │   ├── Alert.tsx        # From auth PRP
│   │       │   ├── Badge.tsx        # From dashboard PRP
│   │       │   ├── Spinner.tsx      # From auth PRP
│   │       │   ├── TextArea.tsx     # NEW
│   │       │   ├── Select.tsx       # NEW
│   │       │   ├── Checkbox.tsx     # NEW
│   │       │   ├── Radio.tsx        # NEW
│   │       │   ├── Label.tsx        # NEW
│   │       │   ├── Progress.tsx     # NEW
│   │       │   ├── Modal.tsx        # NEW
│   │       │   ├── Toast.tsx        # NEW
│   │       │   ├── Tabs.tsx         # NEW
│   │       │   ├── Table.tsx        # NEW
│   │       │   ├── Avatar.tsx       # NEW
│   │       │   └── index.ts         # NEW: Exports
│   │       └── layout/
│   │           ├── Container.tsx    # NEW
│   │           ├── Grid.tsx         # NEW
│   │           └── Stack.tsx        # NEW
```

### Known Gotchas & Library Quirks
```typescript
// CRITICAL: All components must accept className prop
// CRITICAL: Forward ref properly for input components
// CRITICAL: Use proper ARIA attributes
// CRITICAL: Support disabled state consistently
// CRITICAL: Use data-* attributes for styling variants
// CRITICAL: Handle keyboard navigation
// CRITICAL: Focus management for modals
// CRITICAL: Proper contrast ratios
```

## Implementation Blueprint

### Component structure

```typescript
// TextArea.tsx
interface TextareaProps extends React.TextareaHTMLAttributes<HTMLTextAreaElement> {
  label?: string
  error?: string
  rows?: number
}

// Select.tsx
interface SelectOption {
  value: string
  label: string
}

interface SelectProps {
  label?: string
  options: SelectOption[]
  value?: string
  onChange: (value: string) => void
  error?: string
  placeholder?: string
}

// Modal.tsx
interface ModalProps {
  open: boolean
  onClose: () => void
  title?: string
  children: React.ReactNode
  size?: 'sm' | 'md' | 'lg' | 'xl'
}
```

### List of tasks

```yaml
Task 1: Create Form Components
CREATE frontend/src/components/ui/TextArea.tsx:
  - Label, error, rows props
  - Resizable option
  - Character count option
  - Follow Input component pattern

CREATE frontend/src/components/ui/Select.tsx:
  - Label, options, value props
  - Native select (for MVP)
  - Error display
  - Placeholder support

CREATE frontend/src/components/ui/Checkbox.tsx:
  - Checked, onChange, label props
  - Indeterminate state
  - Disabled state
  - Proper ARIA

CREATE frontend/src/components/ui/Radio.tsx:
  - Group of radio buttons
  - Name, options, value props
  - Label for each option
  - Error display

CREATE frontend/src/components/ui/Label.tsx:
  - htmlFor prop
  - Required indicator
  - Helper text
  - Disabled state

Task 2: Create Feedback Components
CREATE frontend/src/components/ui/Toast.tsx:
  - Type (success/error/warning/info)
  - Message content
  - Auto-dismiss
  - Position (top-right, etc.)
  - Animation

CREATE frontend/src/components/ui/Modal.tsx:
  - Open, onClose props
  - Title, children props
  - Size variants
  - Overlay backdrop
  - Close on escape
  - Close on backdrop click
  - Focus trap

CREATE frontend/src/components/ui/ConfirmDialog.tsx:
  - Specialized modal for confirmations
  - Title, message props
  - Confirm/cancel buttons
  - Danger styling

Task 3: Create Data Display Components
CREATE frontend/src/components/ui/Table.tsx:
  - Columns, data props
  - Sortable headers (optional)
  - Row actions
  - Empty state
  - Loading skeleton

CREATE frontend/src/components/ui/Avatar.tsx:
  - Src, alt, fallback props
  - Size variants
  - Initials fallback
  - Online status indicator

Task 4: Create Navigation Components
CREATE frontend/src/components/ui/Tabs.tsx:
  - Tabs, defaultTab props
  - onChange callback
  - Horizontal/vertical orientation
  - Active tab styling

Task 5: Create Layout Components
CREATE frontend/src/components/layout/Container.tsx:
  - Max-width constraint
  - Padding
  - Center content
  - Responsive

CREATE frontend/src/components/layout/Grid.tsx:
  - Cols prop (responsive)
  - Gap prop
  - Children grid items

CREATE frontend/src/components/layout/Stack.tsx:
  - Direction (row/column)
  - Spacing prop
  - Align items
  - Justify content

Task 6: Create Component Index
CREATE frontend/src/components/ui/index.ts:
  - Export all UI components
  - Barrel export for easy imports
  - Organize by category

Task 7: Update Existing Components
UPDATE frontend/src/components/ui/Button.tsx:
  - Add more variants (ghost, link)
  - Add size prop (sm, md, lg)
  - Add leftIcon, rightIcon props
  - Improve accessibility

UPDATE frontend/src/components/ui/Input.tsx:
  - Add helper text prop
  - Add left/right icons
  - Add disabled styling

Task 8: Create Component Stories (Optional)
CREATE frontend/src/components/ui/__stories__/Button.stories.tsx:
  - Storybook stories for components
  - Variant examples
  - Interactive playground

Task 9: Create Component Tests
CREATE frontend/src/components/ui/__tests__/Button.test.tsx:
  - Test render
  - Test click handler
  - Test disabled state
  - Test variants

CREATE similar tests for other components

Task 10: Create Documentation
CREATE frontend/src/components/ui/README.md:
  - Component catalog
  - Usage examples
  - Props documentation
  - Design guidelines
```

### Per task pseudocode

```typescript
// Task 1: TextArea component
// components/ui/TextArea.tsx
import { forwardRef, TextareaHTMLAttributes } from 'react'
import { Label } from './Label'

interface TextareaProps extends TextareaHTMLAttributes<HTMLTextAreaElement> {
  label?: string
  error?: string
  helperText?: string
  showCount?: boolean
  maxLength?: number
}

export const TextArea = forwardRef<HTMLTextAreaElement, TextareaProps>(
  ({ label, error, helperText, showCount, maxLength, value, className = '', ...props }, ref) => {
    const currentLength = value?.toString().length || 0

    return (
      <div className="w-full">
        {label && (
          <Label className="mb-1.5 block">
            {label}
          </Label>
        )}
        <textarea
          ref={ref}
          value={value}
          maxLength={maxLength}
          className={`w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500 ${
            error ? 'border-red-500' : 'border-gray-300'
          } resize-y ${className}`}
          {...props}
        />
        <div className="flex justify-between mt-1">
          {helperText && !error && (
            <p className="text-sm text-gray-500">{helperText}</p>
          )}
          {error && (
            <p className="text-sm text-red-500">{error}</p>
          )}
          {showCount && maxLength && (
            <p className="text-sm text-gray-500 ml-auto">
              {currentLength}/{maxLength}
            </p>
          )}
        </div>
      </div>
    )
  }
)

TextArea.displayName = 'TextArea'

// Task 2: Select component
// components/ui/Select.tsx
import { forwardRef } from 'react'

export interface SelectOption {
  value: string
  label: string
  disabled?: boolean
}

interface SelectProps {
  label?: string
  options: SelectOption[]
  value?: string
  onChange: (value: string) => void
  error?: string
  placeholder?: string
  disabled?: boolean
  required?: boolean
}

export const Select = forwardRef<HTMLSelectElement, SelectProps>(
  ({ label, options, value, onChange, error, placeholder, disabled, required, className = '' }, ref) => {
    return (
      <div className="w-full">
        {label && (
          <label className="block text-sm font-medium mb-1 text-gray-700">
            {label}
            {required && <span className="text-red-500 ml-1">*</span>}
          </label>
        )}
        <select
          ref={ref}
          value={value}
          onChange={(e) => onChange(e.target.value)}
          disabled={disabled}
          required={required}
          className={`w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500 disabled:opacity-50 disabled:cursor-not-allowed ${
            error ? 'border-red-500' : 'border-gray-300'
          } ${className}`}
        >
          {placeholder && (
            <option value="">{placeholder}</option>
          )}
          {options.map((option) => (
            <option
              key={option.value}
              value={option.value}
              disabled={option.disabled}
            >
              {option.label}
            </option>
          ))}
        </select>
        {error && (
          <p className="mt-1 text-sm text-red-500">{error}</p>
        )}
      </div>
    )
  }
)

Select.displayName = 'Select'

// Task 2: Modal component
// components/ui/Modal.tsx
import { useEffect, useRef } from 'react'
import { X } from 'lucide-react'

interface ModalProps {
  open: boolean
  onClose: () => void
  title?: string
  children: React.ReactNode
  size?: 'sm' | 'md' | 'lg' | 'xl'
  showClose?: boolean
}

export function Modal({ open, onClose, title, children, size = 'md', showClose = true }: ModalProps) {
  const modalRef = useRef<HTMLDivElement>(null)

  // Focus trap
  useEffect(() => {
    if (open && modalRef.current) {
      const focusableElements = modalRef.current.querySelectorAll(
        'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])'
      )
      const firstElement = focusableElements[0] as HTMLElement
      firstElement?.focus()
    }
  }, [open])

  // Escape key close
  useEffect(() => {
    const handleEscape = (e: KeyboardEvent) => {
      if (e.key === 'Escape' && open) {
        onClose()
      }
    }
    window.addEventListener('keydown', handleEscape)
    return () => window.removeEventListener('keydown', handleEscape)
  }, [open, onClose])

  // Prevent body scroll
  useEffect(() => {
    if (open) {
      document.body.style.overflow = 'hidden'
    } else {
      document.body.style.overflow = ''
    }
    return () => {
      document.body.style.overflow = ''
    }
  }, [open])

  if (!open) return null

  const sizeClasses = {
    sm: 'max-w-md',
    md: 'max-w-lg',
    lg: 'max-w-2xl',
    xl: 'max-w-4xl'
  }

  return (
    <div className="fixed inset-0 z-50 overflow-y-auto">
      {/* Backdrop */}
      <div
        className="fixed inset-0 bg-black bg-opacity-50 transition-opacity"
        onClick={onClose}
      />

      {/* Modal */}
      <div className="flex min-h-full items-center justify-center p-4">
        <div
          ref={modalRef}
          className={`relative bg-white rounded-lg shadow-xl w-full ${sizeClasses[size]} max-h-[90vh] overflow-y-auto`}
        >
          {showClose && (
            <button
              onClick={onClose}
              className="absolute top-4 right-4 text-gray-400 hover:text-gray-600"
              aria-label="Close"
            >
              <X className="w-5 h-5" />
            </button>
          )}

          {title && (
            <div className="px-6 py-4 border-b">
              <h2 className="text-xl font-semibold text-gray-900">{title}</h2>
            </div>
          )}

          <div className="px-6 py-4">
            {children}
          </div>
        </div>
      </div>
    </div>
  )
}

// Task 6: Component index
// components/ui/index.ts
export { Alert } from './Alert'
export { Avatar } from './Avatar'
export { Badge } from './Badge'
export { Button } from './Button'
export { Card } from './Card'
export { Checkbox } from './Checkbox'
export { Input } from './Input'
export { Label } from './Label'
export { Modal } from './Modal'
export { Progress } from './Progress'
export { Radio } from './Radio'
export { Select } from './Select'
export { Spinner } from './Spinner'
export { Table } from './Table'
export { Tabs } from './Tabs'
export { TextArea } from './TextArea'
export { Toast } from './Toast'
export { ConfirmDialog } from './ConfirmDialog'
export { EmptyState } from './EmptyState'

// Task 9: Tests
// components/ui/__tests__/Button.test.tsx
import { render, screen, fireEvent } from '@testing-library/react'
import { Button } from '../Button'

describe('Button', () => {
  it('renders button with text', () => {
    render(<Button>Click me</Button>)
    expect(screen.getByText('Click me')).toBeInTheDocument()
  })

  it('calls onClick when clicked', () => {
    const handleClick = jest.fn()
    render(<Button onClick={handleClick}>Click me</Button>)
    fireEvent.click(screen.getByText('Click me'))
    expect(handleClick).toHaveBeenCalledTimes(1)
  })

  it('shows loading state', () => {
    render(<Button isLoading>Loading...</Button>)
    expect(screen.getByText('Loading...')).toBeInTheDocument()
    expect(screen.getByRole('button')).toBeDisabled()
  })

  it('applies variant classes', () => {
    const { rerender } = render(<Button variant="primary">Primary</Button>)
    expect(screen.getByRole('button')).toHaveClass('bg-primary-600')

    rerender(<Button variant="danger">Danger</Button>)
    expect(screen.getByRole('button')).toHaveClass('bg-red-600')
  })
})
```

### Integration Points

```typescript
// Use throughout the app
import { Button, Input, Modal, Select } from '@/components/ui'

// Example usage:
<Button variant="primary" size="lg" onClick={handleClick}>
  Click Me
</Button>

<Select
  label="Choose an option"
  options={[{ value: '1', label: 'One' }]}
  value={value}
  onChange={setValue}
/>

<Modal open={open} onClose={() => setOpen(false)} title="My Modal">
  <p>Modal content</p>
</Modal>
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
```bash
cd frontend
npm test
```

### Level 3: Integration Test
```bash
# Start dev server
cd frontend
npm run dev

# Navigate to various pages and verify:
# 1. All components render correctly
# 2. Variants display properly
# 3. Interactions work
# 4. Accessibility (keyboard nav, screen readers)
# 5. Responsive design
```

## Final Validation Checklist
- [ ] All components have TypeScript types
- [ ] All components export properly
- [ ] Components accept className prop
- [ ] Components support disabled state
- [ ] Components have proper ARIA attributes
- [ ] Keyboard navigation works
- [ ] Focus management is correct
- [ ] Color contrast meets WCAG standards
- [ ] Components are responsive
- [ ] Tests pass for all components
- [ ] No console errors
- [ ] Components documented

---

## Anti-Patterns to Avoid
- ❌ Don't hardcode colors - use Tailwind classes
- ❌ Don't forget to forward refs
- ❌ Don't use inline styles - use Tailwind
- ❌ Don't forget ARIA labels
- ❌ Don't ignore keyboard navigation
- ❌ Don't create overly complex components
- ❌ Don't forget error states
- ❌ Don't ignore loading states

## Confidence Score: 10/10

Very high confidence due to:
- Standard component patterns
- Clear TypeScript typing
- Well-documented patterns
- Simple, focused components
- No external dependencies beyond what we have
