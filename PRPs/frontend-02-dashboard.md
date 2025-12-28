name: "Frontend Feature 2: Dashboard and Resume List"
description: |

## Purpose
Implement the main dashboard showing user's resumes, usage stats, and quick actions.

## Goal
Create a user-friendly dashboard that displays all resumes and provides navigation to features.

## Why
- **Business value**: Main hub for user interaction
- **Integration**: Displays data from upload/generate features
- **Problems solved**: Users need to see and manage their resumes

## What
Dashboard with:
- List of user's resumes
- Usage statistics display
- Quick action buttons
- Empty state for new users
- Resume card components
- Delete functionality
- Usage limit indicator

### Success Criteria
- [ ] Dashboard displays user's resumes
- [ ] Usage stats show correctly
- [ ] Can delete resumes
- [ ] Empty state shows helpful message
- [ ] Quick actions work
- [ ] Responsive design
- [ ] All tests pass

## All Needed Context

### Documentation & References
```yaml
# MUST READ
- skill: skills/frontend/SKILL.md
  why: React Query patterns, component structure

- file: PRPs/frontend-01-auth-ui.md
  why: Auth patterns, Navbar component

- file: PRPs/02-mvp-resume-upload.md
  why: Resume data structure

- file: PRPs/05-mvp-usage-tracking.md
  why: Usage API endpoints
```

### Current Codebase tree
```bash
apply-right/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ui/                  # Has Button, Input, Card
│   │   │   ├── layout/
│   │   │   │   └── Navbar.tsx       # From auth PRP
│   │   │   └── resume/              # Empty - need resume components
│   │   ├── pages/
│   │   │   └── DashboardPage.tsx    # Placeholder
│   │   ├── services/
│   │   │   ├── api.ts               # Has axios client
│   │   │   ├── auth.ts              # Has auth service
│   │   │   └── resumes.ts           # Need to create
│   │   ├── hooks/
│   │   │   └── useResumes.ts        # Need to create
│   │   └── types/
│   │       └── index.ts             # Has Resume type
```

### Desired Codebase tree
```bash
apply-right/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── layout/
│   │   │   │   └── Navbar.tsx       # From auth PRP
│   │   │   ├── resume/
│   │   │   │   ├── ResumeCard.tsx   # NEW: Resume display card
│   │   │   │   ├── ResumeList.tsx   # NEW: List of resumes
│   │   │   │   └── UsageCard.tsx    # NEW: Usage stats display
│   │   │   └── ui/
│   │   │       ├── Badge.tsx        # NEW: Status badge
│   │   │       └── EmptyState.tsx   # NEW: Empty state component
│   │   ├── pages/
│   │   │   └── DashboardPage.tsx    # Implement
│   │   ├── services/
│   │   │   └── resumes.ts           # NEW: Resume API calls
│   │   └── hooks/
│   │       ├── useResumes.ts        # NEW: Resume queries
│   │       └── usage.ts             # NEW: Usage queries
```

### Known Gotchas & Library Quirks
```typescript
// CRITICAL: React Query queries need proper cache keys
// CRITICAL: Handle loading states for lists
// CRITICAL: Handle empty lists gracefully
// CRITICAL: Delete needs confirmation
// CRITICAL: Refresh queries after mutations
// CRITICAL: Handle pagination for large lists (future)
// CRITICAL: Format dates correctly
// CRITICAL: Handle long text truncation
```

## Implementation Blueprint

### Component structure

```typescript
// components/resume/ResumeCard.tsx
interface ResumeCardProps {
  resume: Resume
  onDelete: (id: number) => void
  onView: (id: number) => void
}

// components/resume/UsageCard.tsx
interface UsageCardProps {
  usage: UsageResponse
}

// hooks/useResumes.ts
export function useResumes() { /* React Query query */ }
export function useDeleteResume() { /* React Query mutation */ }
```

### List of tasks

```yaml
Task 1: Create Resume Service
CREATE frontend/src/services/resumes.ts:
  - getResumes() -> Resume[]
  - getResume(id) -> Resume
  - deleteResume(id) -> void
  - Use api client
  - Handle errors

Task 2: Create Resume Hooks
CREATE frontend/src/hooks/useResumes.ts:
  - useResumes() query
  - useDeleteResume() mutation
  - Invalidate cache on delete
  - Error handling

Task 3: Create Usage Hook
CREATE frontend/src/hooks/useUsage.ts:
  - useUsage() query
  - Fetch from /usage/me endpoint
  - Cache results

Task 4: Create UI Components
CREATE frontend/src/components/ui/Badge.tsx:
  - Props: variant (success/warning/info/error)
  - Small colored badges
  - For status indicators

CREATE frontend/src/components/ui/EmptyState.tsx:
  - Props: icon, title, description, action
  - Centered layout
  - Optional action button

CREATE frontend/src/components/ui/ConfirmDialog.tsx:
  - Props: open, onConfirm, onCancel, title, message
  - Modal dialog for confirmations
  - Danger zone styling

Task 5: Create ResumeCard Component
CREATE frontend/src/components/resume/ResumeCard.tsx:
  - Display resume title
  - Show creation date
  - Show optimization status
  - Action buttons: View, Download, Delete
  - Truncate long content preview
  - Loading state for actions

Task 6: Create UsageCard Component
CREATE frontend/src/components/resume/UsageCard.tsx:
  - Display generations used/limit
  - Progress bar for usage
  - Reset date display
  - Upgrade prompt if at limit
  - Color coding (green/yellow/red)

Task 7: Create ResumeList Component
CREATE frontend/src/components/resume/ResumeList.tsx:
  - Map resumes to ResumeCards
  - Grid or list layout
  - Loading skeleton
  - Empty state
  - Error state

Task 8: Implement DashboardPage
UPDATE frontend/src/pages/DashboardPage.tsx:
  - Use Navbar layout
  - Fetch resumes and usage
  - Display UsageCard
  - Display ResumeList
  - Quick action buttons (Upload, Generate)
  - Loading state
  - Error state

Task 9: Update Resume Types
UPDATE frontend/src/types/index.ts:
  - Add UsageResponse type
  - Update Resume type if needed
  - Add ResumeListItem type for list display

Task 10: Create Tests
CREATE frontend/src/components/resume/__tests__/ResumeCard.test.tsx:
  - Test card renders
  - Test action buttons
  - Test delete confirmation

CREATE frontend/src/components/resume/__tests__/ResumeList.test.tsx:
  - Test list renders
  - Test empty state
  - Test loading state

CREATE frontend/src/pages/__tests__/DashboardPage.test.tsx:
  - Test page loads
  - Test displays usage
  - Test displays resumes
  - Test navigation actions
```

### Per task pseudocode

```typescript
// Task 1: Resume service
// services/resumes.ts
import api from './api'
import type { Resume } from '@/types'

export const resumeService = {
  async getResumes(): Promise<Resume[]> {
    const response = await api.get<Resume[]>('/resumes')
    return response.data
  },

  async getResume(id: number): Promise<Resume> {
    const response = await api.get<Resume>(`/resumes/${id}`)
    return response.data
  },

  async deleteResume(id: number): Promise<void> {
    await api.delete(`/resumes/${id}`)
  }
}

// Task 2: Resume hooks
// hooks/useResumes.ts
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { resumeService } from '@/services/resumes'
import { useNavigate } from 'react-router-dom'

export function useResumes() {
  return useQuery({
    queryKey: ['resumes'],
    queryFn: resumeService.getResumes,
    retry: 1
  })
}

export function useDeleteResume() {
  const queryClient = useQueryClient()
  const navigate = useNavigate()

  return useMutation({
    mutationFn: (id: number) => resumeService.deleteResume(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['resumes'] })
    },
    onError: (error) => {
      console.error('Delete failed:', error)
    }
  })
}

// Task 3: Usage hook
// hooks/useUsage.ts
import { useQuery } from '@tanstack/react-query'
import type { UsageResponse } from '@/types'

export function useUsage() {
  return useQuery({
    queryKey: ['usage'],
    queryFn: async () => {
      const response = await api.get<UsageResponse>('/usage/me')
      return response.data
    }
  })
}

// Task 4: Badge component
// components/ui/Badge.tsx
interface BadgeProps {
  variant: 'success' | 'warning' | 'error' | 'info'
  children: React.ReactNode
}

export function Badge({ variant, children }: BadgeProps) {
  const colors = {
    success: 'bg-green-100 text-green-800',
    warning: 'bg-yellow-100 text-yellow-800',
    error: 'bg-red-100 text-red-800',
    info: 'bg-blue-100 text-blue-800'
  }

  return (
    <span className={`px-2 py-1 rounded-full text-xs font-medium ${colors[variant]}`}>
      {children}
    </span>
  )
}

// Task 5: ResumeCard component
// components/resume/ResumeCard.tsx
import { formatDistanceToNow } from 'date-fns'
import { Resume } from '@/types'
import { Button } from '@/components/ui/Button'
import { Card } from '@/components/ui/Card'
import { Badge } from '@/components/ui/Badge'
import { Trash2, Download, Eye } from 'lucide-react'

interface ResumeCardProps {
  resume: Resume
  onDelete: (id: number) => void
  onView: (id: number) => void
  onDownload: (id: number) => void
}

export function ResumeCard({ resume, onDelete, onView, onDownload }: ResumeCardProps) {
  const hasOptimized = !!resume.optimized_content

  return (
    <Card className="p-4 hover:shadow-md transition-shadow">
      <div className="flex justify-between items-start mb-3">
        <div className="flex-1">
          <h3 className="font-semibold text-lg text-gray-900">
            {resume.title}
          </h3>
          <p className="text-sm text-gray-500">
            Created {formatDistanceToNow(new Date(resume.created_at), { addSuffix: true })}
          </p>
        </div>
        {hasOptimized && (
          <Badge variant="success">Optimized</Badge>
        )}
      </div>

      {resume.job_description && (
        <div className="mb-3">
          <p className="text-sm text-gray-600">
            <span className="font-medium">Optimized for:</span> {resume.job_description.slice(0, 100)}
            {resume.job_description.length > 100 && '...'}
          </p>
        </div>
      )}

      <div className="flex gap-2">
        {hasOptimized ? (
          <>
            <Button
              variant="outline"
              size="sm"
              onClick={() => onView(resume.id)}
            >
              <Eye className="w-4 h-4 mr-1" />
              View
            </Button>
            <Button
              variant="primary"
              size="sm"
              onClick={() => onDownload(resume.id)}
            >
              <Download className="w-4 h-4 mr-1" />
              Download
            </Button>
          </>
        ) : (
          <Button
            variant="outline"
            size="sm"
            onClick={() => onView(resume.id)}
            disabled
          >
            Not Optimized
          </Button>
        )}
        <Button
          variant="danger"
          size="sm"
          onClick={() => onDelete(resume.id)}
        >
          <Trash2 className="w-4 h-4" />
        </Button>
      </div>
    </Card>
  )
}

// Task 8: Dashboard page
// pages/DashboardPage.tsx
import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useResumes, useDeleteResume } from '@/hooks/useResumes'
import { useUsage } from '@/hooks/useUsage'
import { useAuth } from '@/hooks/useAuth'
import { Navbar } from '@/components/layout/Navbar'
import { ResumeList } from '@/components/resume/ResumeList'
import { UsageCard } from '@/components/resume/UsageCard'
import { Button } from '@/components/ui/Button'
import { Spinner } from '@/components/ui/Spinner'
import { Alert } from '@/components/ui/Alert'
import { Plus, Upload } from 'lucide-react'
import { ConfirmDialog } from '@/components/ui/ConfirmDialog'

export function DashboardPage() {
  const { user } = useAuth()
  const { data: resumes, isLoading, error } = useResumes()
  const { data: usage } = useUsage()
  const deleteResume = useDeleteResume()
  const navigate = useNavigate()

  const [deleteId, setDeleteId] = useState<number | null>(null)

  const handleDelete = () => {
    if (deleteId) {
      deleteResume.mutate(deleteId, {
        onSuccess: () => setDeleteId(null)
      })
    }
  }

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <Spinner />
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      <main className="max-w-7xl mx-auto px-4 py-8">
        <div className="flex justify-between items-center mb-8">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">
              Welcome, {user?.full_name || user?.email}!
            </h1>
            <p className="text-gray-600 mt-1">
              Manage and optimize your resumes
            </p>
          </div>
          <Button onClick={() => navigate('/upload')}>
            <Upload className="w-4 h-4 mr-2" />
            Upload Resume
          </Button>
        </div>

        {error && (
          <Alert type="error" message="Failed to load resumes" />
        )}

        {usage && <UsageCard usage={usage} />}

        <div className="mt-8">
          <div className="flex justify-between items-center mb-4">
            <h2 className="text-xl font-semibold text-gray-900">
              Your Resumes
            </h2>
            <Button
              variant="outline"
              onClick={() => navigate('/generate')}
            >
              <Plus className="w-4 h-4 mr-2" />
              Generate New
            </Button>
          </div>

          <ResumeList
            resumes={resumes || []}
            onDelete={setDeleteId}
            onView={(id) => navigate(`/resumes/${id}`)}
            onDownload={(id) => {
              // Trigger download
              window.location.href = `/api/v1/resumes/${id}/download`
            }}
          />
        </div>

        <ConfirmDialog
          open={deleteId !== null}
          onConfirm={handleDelete}
          onCancel={() => setDeleteId(null)}
          title="Delete Resume"
          message="Are you sure you want to delete this resume? This action cannot be undone."
        />
      </main>
    </div>
  )
}
```

### Integration Points
```typescript
// Add to App.tsx routes:
{
  path: '/dashboard',
  element: (
    <ProtectedRoute>
      <DashboardPage />
    </ProtectedRoute>
  )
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
// components/resume/__tests__/ResumeCard.test.tsx
import { render, screen, fireEvent } from '@testing-library/react'
import { ResumeCard } from '../ResumeCard'

const mockResume: Resume = {
  id: 1,
  user_id: 1,
  title: 'Test Resume',
  original_content: 'Original',
  optimized_content: 'Optimized',
  job_description: 'Job description',
  created_at: '2025-01-01T00:00:00Z',
  updated_at: '2025-01-01T00:00:00Z'
}

describe('ResumeCard', () => {
  it('renders resume card', () => {
    render(
      <ResumeCard
        resume={mockResume}
        onDelete={jest.fn()}
        onView={jest.fn()}
        onDownload={jest.fn()}
      />
    )
    expect(screen.getByText('Test Resume')).toBeInTheDocument()
  })

  it('calls delete callback', () => {
    const onDelete = jest.fn()
    render(
      <ResumeCard
        resume={mockResume}
        onDelete={onDelete}
        onView={jest.fn()}
        onDownload={jest.fn()}
      />
    )
    fireEvent.click(screen.getByRole('button', { name: /delete/i }))
    expect(onDelete).toHaveBeenCalledWith(1)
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

# Navigate to http://localhost:5173/dashboard

# Test:
# 1. Page loads with user info
# 2. Usage card displays correctly
# 3. Resume list shows user's resumes
# 4. Empty state shows when no resumes
# 5. Delete button shows confirmation
# 6. Delete removes resume from list
# 7. View button navigates correctly
# 8. Download button triggers download
```

## Final Validation Checklist
- [ ] Type check passes: `npm run type-check`
- [ ] Lint passes: `npm run lint`
- [ ] Tests pass: `npm test`
- [ ] Dashboard displays user info
- [ ] Usage stats display correctly
- [ ] Resume list renders
- [ ] Empty state shows
- [ ] Delete works with confirmation
- [ ] Download works
- [ ] Navigation works
- [ ] Loading states show
- [ ] Errors display correctly
- [ ] Responsive on mobile

---

## Anti-Patterns to Avoid
- ❌ Don't fetch data in useEffect - use React Query
- ❌ Don't forget to invalidate cache after mutations
- ❌ Don't show raw dates - format them
- ❌ Don't let users delete without confirmation
- ❌ Don't show delete for other users' resumes
- ❌ Don't forget loading states for lists
- ❌ Don't display very long content - truncate it
- ❌ Don't hardcode navigation paths

## Confidence Score: 9/10

High confidence due to:
- Standard React Query patterns
- Clear component hierarchy
- Well-defined data structures
- Common dashboard patterns
