name: "Frontend Feature 3: Resume Upload and Generation UI"
description: |

## Purpose
Implement the resume upload and AI generation interface.

## Goal
Create user-friendly pages for uploading resumes and generating optimized versions.

## Why
- **Business value**: Core user workflow
- **Integration**: Connects to backend upload and generation APIs
- **Problems solved**: Users can easily upload and generate resumes

## What
Resume generation UI with:
- File upload with drag-and-drop
- Job description input
- Generation progress
- Result display
- Edit before download
- Error handling

### Success Criteria
- [ ] Users can upload PDF resumes
- [ ] Job description input works
- [ ] Generation progress shows
- [ ] Results display correctly
- [ ] Can edit before download
- [ ] Download works
- [ ] All tests pass

## All Needed Context

### Documentation & References
```yaml
# MUST READ
- skill: skills/frontend/SKILL.md
  why: Form handling, React Query mutations

- file: PRPs/02-mvp-resume-upload.md
  why: Upload API endpoint, file validation

- file: PRPs/03-mvp-ai-generation.md
  why: Generation API, request/response format

- file: PRPs/04-mvp-resume-download.md
  why: Download endpoint

- url: https://react-dropzone.js.org/
  why: File upload with drag-and-drop
```

### Current Codebase tree
```bash
apply-right/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ui/                  # Has base components
│   │   │   └── resume/
│   │   │       └── UploadZone.tsx   # Need to create
│   │   ├── pages/
│   │   │   ├── UploadPage.tsx       # Need to create
│   │   │   └── GeneratePage.tsx     # Need to create
│   │   ├── services/
│   │   │   └── resumes.ts           # Has basic CRUD
│   │   └── hooks/
│   │       └── useResumes.ts        # Has basic hooks
```

### Desired Codebase tree
```bash
apply-right/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ui/
│   │   │   │   └── Progress.tsx     # NEW: Progress bar
│   │   │   └── resume/
│   │   │       ├── UploadZone.tsx   # NEW: File upload component
│   │   │       ├── JobDescription.tsx # NEW: JD input
│   │   │       ├── GenerationProgress.tsx # NEW: AI progress
│   │   │       └── ResultView.tsx   # NEW: View/edit result
│   │   ├── pages/
│   │   │   ├── UploadPage.tsx       # NEW: Upload flow
│   │   │   └── GeneratePage.tsx     # NEW: Generation flow
│   │   ├── services/
│   │   │   └── resumes.ts           # Add upload, generate
│   │   └── hooks/
│   │       └── useResumes.ts        # Add upload, generate mutations
```

### Known Gotchas & Library Quirks
```typescript
// CRITICAL: File upload requires FormData
// CRITICAL: Progress tracking for AI generation
// CRITICAL: Handle large file uploads
// CRITICAL: Validate file type on client too
// CRITICAL: Show upload progress
// CRITICAL: Handle AI generation timeouts
// CRITICAL: Job description can be long
// CRITICAL: Edit mode needs proper state
```

## Implementation Blueprint

### Component structure

```typescript
// components/resume/UploadZone.tsx
interface UploadZoneProps {
  onUpload: (file: File) => void
  isUploading: boolean
}

// components/resume/JobDescription.tsx
interface JobDescriptionProps {
  value: string
  onChange: (value: string) => void
}

// hooks/useResumes.ts
export function useUploadResume() { /* mutation */ }
export function useGenerateResume() { /* mutation */ }
```

### List of tasks

```yaml
Task 1: Update Resume Service
UPDATE frontend/src/services/resumes.ts:
  - uploadResume(file: File) -> Resume
  - generateResume(resumeId, jobDescription) -> Resume
  - Use FormData for upload
  - Handle file responses

Task 2: Create Upload Hook
UPDATE frontend/src/hooks/useResumes.ts:
  - useUploadResume() mutation
  - Progress tracking
  - Error handling
  - Invalidate queries

Task 3: Create Generate Hook
UPDATE frontend/src/hooks/useResumes.ts:
  - useGenerateResume() mutation
  - Optimistic updates
  - Error handling
  - Redirect to result page

Task 4: Create Progress Component
CREATE frontend/src/components/ui/Progress.tsx:
  - Linear progress bar
  - Percentage display
  - Indeterminate mode
  - Status text

Task 5: Create UploadZone Component
CREATE frontend/src/components/resume/UploadZone.tsx:
  - Drag and drop zone
  - File input fallback
  - File type validation
  - File size display
  - Upload button
  - Loading state

Task 6: Create JobDescription Component
CREATE frontend/src/components/resume/JobDescription.tsx:
  - Large textarea
  - Character counter
  - Placeholder text with example
  - Paste button
  - Validation

Task 7: Create GenerationProgress Component
CREATE frontend/src/components/resume/GenerationProgress.tsx:
  - Progress indicator
  - Status messages
  - Steps: Uploading -> Analyzing -> Generating -> Done
  - Estimated time (optional)

Task 8: Create ResultView Component
CREATE frontend/src/components/resume/ResultView.tsx:
  - Side-by-side comparison (optional)
  - Editable optimized content
  - Download button
  - Back to dashboard
  - Copy to clipboard
  - Regenerate button

Task 9: Implement UploadPage
CREATE frontend/src/pages/UploadPage.tsx:
  - UploadZone component
  - Success state
  - Redirect to generate
  - Error handling
  - Navbar layout

Task 10: Implement GeneratePage
CREATE frontend/src/pages/GeneratePage.tsx:
  - Select resume dropdown
  - JobDescription input
  - Generate button
  - GenerationProgress during generation
  - Redirect to result on success
  - Navbar layout

Task 11: Implement ResultPage
CREATE frontend/src/pages/ResultPage.tsx:
  - ResultView component
  - Load resume by ID
  - Edit functionality
  - Download button
  - Navbar layout

Task 12: Create Tests
CREATE frontend/src/components/resume/__tests__/UploadZone.test.tsx:
  - Test drag and drop
  - Test file selection
  - Test validation

CREATE frontend/src/components/resume/__tests__/JobDescription.test.tsx:
  - Test input changes
  - Test character count
  - Test validation
```

### Per task pseudocode

```typescript
// Task 1: Upload service
// services/resumes.ts
async uploadResume(file: File): Promise<Resume> {
  const formData = new FormData()
  formData.append('file', file)

  const response = await api.post<Resume>('/resumes/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    },
    onUploadProgress: (progressEvent) => {
      // Track progress if needed
      const progress = Math.round(
        (progressEvent.loaded * 100) / (progressEvent.total || 1)
      )
    }
  })

  return response.data
}

async generateResume(resumeId: number, jobDescription: string): Promise<Resume> {
  const response = await api.post<Resume>(`/resumes/${resumeId}/generate`, {
    resume_id: resumeId,
    job_description: jobDescription
  })
  return response.data
}

// Task 2-3: Hooks
// hooks/useResumes.ts
export function useUploadResume() {
  const queryClient = useQueryClient()
  const navigate = useNavigate()

  return useMutation({
    mutationFn: (file: File) => resumeService.uploadResume(file),
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: ['resumes'] })
      navigate(`/generate/${data.id}`)
    }
  })
}

export function useGenerateResume() {
  const queryClient = useQueryClient()
  const navigate = useNavigate()

  return useMutation({
    mutationFn: ({ resumeId, jobDescription }: { resumeId: number, jobDescription: string }) =>
      resumeService.generateResume(resumeId, jobDescription),
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: ['resumes'] })
      navigate(`/resumes/${data.id}`)
    }
  })
}

// Task 5: UploadZone
// components/resume/UploadZone.tsx
import { useCallback, useState } from 'react'
import { useDropzone } from 'react-dropzone'
import { Upload, File, X } from 'lucide-react'

interface UploadZoneProps {
  onUpload: (file: File) => void
  isUploading: boolean
}

export function UploadZone({ onUpload, isUploading }: UploadZoneProps) {
  const [file, setFile] = useState<File | null>(null)

  const onDrop = useCallback((acceptedFiles: File[]) => {
    if (acceptedFiles.length > 0) {
      setFile(acceptedFiles[0])
    }
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf']
    },
    maxFiles: 1,
    maxSize: 5 * 1024 * 1024 // 5MB
  })

  const handleUpload = () => {
    if (file) {
      onUpload(file)
    }
  }

  const handleRemove = () => {
    setFile(null)
  }

  return (
    <div className="space-y-4">
      {!file ? (
        <div
          {...getRootProps()}
          className={`border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors ${
            isDragActive
              ? 'border-primary-500 bg-primary-50'
              : 'border-gray-300 hover:border-gray-400'
          }`}
        >
          <input {...getInputProps()} />
          <Upload className="w-12 h-12 mx-auto mb-4 text-gray-400" />
          {isDragActive ? (
            <p className="text-gray-600">Drop your resume here...</p>
          ) : (
            <div>
              <p className="text-gray-900 font-medium">
                Drag & drop your resume here
              </p>
              <p className="text-gray-500 text-sm mt-1">
                or click to browse (PDF only, max 5MB)
              </p>
            </div>
          )}
        </div>
      ) : (
        <div className="border rounded-lg p-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <File className="w-8 h-8 text-red-500" />
            <div>
              <p className="font-medium text-gray-900">{file.name}</p>
              <p className="text-sm text-gray-500">
                {(file.size / 1024 / 1024).toFixed(2)} MB
              </p>
            </div>
          </div>
          <button
            onClick={handleRemove}
            disabled={isUploading}
            className="p-2 hover:bg-gray-100 rounded"
          >
            <X className="w-5 h-5" />
          </button>
        </div>
      )}

      {file && (
        <Button
          onClick={handleUpload}
          isLoading={isUploading}
          className="w-full"
        >
          Upload Resume
        </Button>
      )}
    </div>
  )
}

// Task 7: GenerationProgress
// components/resume/GenerationProgress.tsx
interface GenerationProgressProps {
  stage: 'uploading' | 'analyzing' | 'generating' | 'complete'
}

export function GenerationProgress({ stage }: GenerationProgressProps) {
  const stages = [
    { key: 'uploading', label: 'Uploading Resume' },
    { key: 'analyzing', label: 'Analyzing Content' },
    { key: 'generating', label: 'Optimizing with AI' },
    { key: 'complete', label: 'Complete!' }
  ]

  const currentStageIndex = stages.findIndex(s => s.key === stage)

  return (
    <div className="space-y-4">
      <div className="flex justify-between items-center">
        <h3 className="text-lg font-semibold">Generating Your Resume</h3>
        <span className="text-sm text-gray-500">
          Step {currentStageIndex + 1} of {stages.length}
        </span>
      </div>

      <div className="space-y-2">
        {stages.map((s, index) => (
          <div
            key={s.key}
            className={`flex items-center gap-3 ${
              index <= currentStageIndex ? 'text-primary-600' : 'text-gray-400'
            }`}
          >
            <div className={`w-8 h-8 rounded-full flex items-center justify-center ${
              index <= currentStageIndex ? 'bg-primary-100' : 'bg-gray-100'
            }`}>
              {index < currentStageIndex ? (
                <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                </svg>
              ) : index === currentStageIndex ? (
                <div className="w-4 h-4 border-2 border-current border-t-transparent rounded-full animate-spin" />
              ) : (
                <span className="text-sm">{index + 1}</span>
              )}
            </div>
            <span className="font-medium">{s.label}</span>
          </div>
        ))}
      </div>
    </div>
  )
}

// Task 9: Upload page
// pages/UploadPage.tsx
import { Navbar } from '@/components/layout/Navbar'
import { UploadZone } from '@/components/resume/UploadZone'
import { useUploadResume } from '@/hooks/useResumes'

export function UploadPage() {
  const uploadResume = useUploadResume()

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      <main className="max-w-2xl mx-auto px-4 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">Upload Your Resume</h1>
          <p className="text-gray-600 mt-2">
            Upload your current resume to get started with AI optimization
          </p>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <UploadZone
            onUpload={(file) => uploadResume.mutate(file)}
            isUploading={uploadResume.isPending}
          />

          {uploadResume.error && (
            <Alert
              type="error"
              message={uploadResume.error.message || 'Upload failed'}
              className="mt-4"
            />
          )}
        </div>
      </main>
    </div>
  )
}

// Task 10: Generate page
// pages/GeneratePage.tsx
import { useState } from 'react'
import { useParams } from 'react-router-dom'
import { useResumes, useGenerateResume } from '@/hooks/useResumes'
import { Navbar } from '@/components/layout/Navbar'
import { JobDescription } from '@/components/resume/JobDescription'
import { GenerationProgress } from '@/components/resume/GenerationProgress'

export function GeneratePage() {
  const { id } = useParams<{ id: string }>()
  const { data: resumes } = useResumes()
  const [jobDescription, setJobDescription] = useState('')
  const [isGenerating, setIsGenerating] = useState(false)

  const generateResume = useGenerateResume()

  const selectedResume = resumes?.find(r => r.id === parseInt(id || '0'))

  const handleGenerate = () => {
    if (selectedResume && jobDescription.trim()) {
      setIsGenerating(true)
      generateResume.mutate(
        {
          resumeId: selectedResume.id,
          jobDescription: jobDescription.trim()
        },
        {
          onSettled: () => setIsGenerating(false)
        }
      )
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      <main className="max-w-4xl mx-auto px-4 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">
            Optimize Your Resume
          </h1>
          <p className="text-gray-600 mt-2">
            Tailor your resume for a specific job opening
          </p>
        </div>

        {isGenerating ? (
          <div className="bg-white rounded-lg shadow p-6">
            <GenerationProgress stage="generating" />
          </div>
        ) : (
          <div className="space-y-6">
            <div className="bg-white rounded-lg shadow p-6">
              <h2 className="text-lg font-semibold mb-4">Selected Resume</h2>
              <p className="text-gray-900">{selectedResume?.title}</p>
              <p className="text-sm text-gray-500">
                {selectedResume?.original_content?.substring(0, 200)}...
              </p>
            </div>

            <div className="bg-white rounded-lg shadow p-6">
              <JobDescription
                value={jobDescription}
                onChange={setJobDescription}
              />
            </div>

            <button
              onClick={handleGenerate}
              disabled={!jobDescription.trim() || generateResume.isPending}
              className="w-full py-3 bg-primary-600 text-white rounded-lg font-medium hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {generateResume.isPending ? 'Generating...' : 'Generate Optimized Resume'}
            </button>

            {generateResume.error && (
              <Alert type="error" message="Generation failed. Please try again." />
            )}
          </div>
        )}
      </main>
    </div>
  )
}
```

### Integration Points
```typescript
// Add to App.tsx routes:
{
  path: '/upload',
  element: (
    <ProtectedRoute>
      <UploadPage />
    </ProtectedRoute>
  )
},
{
  path: '/generate/:id?',
  element: (
    <ProtectedRoute>
      <GeneratePage />
    </ProtectedRoute>
  )
},
{
  path: '/resumes/:id',
  element: (
    <ProtectedRoute>
      <ResultPage />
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

### Level 3: Integration Test
```bash
# Start dev server
cd frontend
npm run dev

# Navigate to http://localhost:5173/upload

# Test:
# 1. Upload page loads
# 2. Drag and drop works
# 3. File selection works
# 4. Upload button works
# 5. Progress shows
# 6. Redirects to generate page
# 7. Job description input works
# 8. Generate button triggers generation
# 9. Progress shows during generation
# 10. Result page displays optimized content
# 11. Download works
```

## Final Validation Checklist
- [ ] Type check passes
- [ ] Lint passes
- [ ] Upload page loads
- [ ] File upload works (drag & drop)
- [ ] File upload works (click to browse)
- [ ] File validation works
- [ ] Upload progress shows
- [ ] Generate page loads
- [ ] Job description input works
- [ ] Generate button triggers API
- [ ] Generation progress shows
- [ ] Result page displays correctly
- [ ] Download button works
- [ ] Edit mode works
- [ ] Error handling works
- [ ] Back navigation works

---

## Anti-Patterns to Avoid
- ❌ Don't forget to set Content-Type for FormData
- ❌ Don't upload without user action
- ❌ Don't show progress if not loading
- ❌ Don't allow generation without job description
- ❌ Don't forget to handle large files
- ❌ Don't block UI during generation
- ❌ Don't lose generated content on navigation
- ❌ Don't edit original content

## Confidence Score: 8/10

Good confidence due to:
- Standard file upload patterns
- Clear React Query usage
- Simple form handling

Minor uncertainty on:
- Exact AI generation timing (may need progress simulation)
- Edit functionality complexity
