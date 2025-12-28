import { useCallback, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Navbar } from '@/components/layout/Navbar'
import { useUploadResume } from '@/hooks/useResumes'
import { Alert } from '@/components/ui/Alert'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'

export function UploadResumePage() {
  const navigate = useNavigate()
  const uploadResume = useUploadResume()

  const [title, setTitle] = useState('')
  const [file, setFile] = useState<File | null>(null)
  const [dragActive, setDragActive] = useState(false)
  const [error, setError] = useState<string>('')

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')

    if (!title.trim()) {
      setError('Please enter a title for your resume')
      return
    }

    if (!file) {
      setError('Please select a PDF file to upload')
      return
    }

    if (file.type !== 'application/pdf') {
      setError('Only PDF files are supported')
      return
    }

    try {
      await uploadResume.mutateAsync({ title: title.trim(), file })
      navigate('/dashboard')
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Upload failed. Please try again.')
    }
  }

  const handleDrag = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true)
    } else if (e.type === 'dragleave') {
      setDragActive(false)
    }
  }, [])

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)

    const droppedFile = e.dataTransfer.files?.[0]
    if (droppedFile) {
      if (droppedFile.type === 'application/pdf') {
        setFile(droppedFile)
        setError('')
      } else {
        setError('Only PDF files are supported')
      }
    }
  }, [])

  const apiError = uploadResume.error as any
  const errorMessage = apiError?.response?.data?.detail || apiError?.message || ''

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      <main className="max-w-2xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <button
          onClick={() => navigate('/dashboard')}
          className="text-gray-600 hover:text-gray-900 mb-6 flex items-center gap-2"
        >
          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
          </svg>
          Back to Dashboard
        </button>

        <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-8">
          <h1 className="text-2xl font-bold text-gray-900 mb-6">Upload Resume</h1>

          {errorMessage && (
            <Alert type="error" message={errorMessage} onClose={() => uploadResume.reset()} />
          )}

          {error && (
            <Alert type="error" message={error} onClose={() => setError('')} />
          )}

          <form onSubmit={handleSubmit} className="space-y-6">
            <Input
              label="Resume Title"
              type="text"
              id="title"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="e.g., Software Engineer Resume"
              required
            />

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Resume File (PDF)
              </label>
              <div
                className={`border-2 border-dashed rounded-lg p-8 text-center transition-colors ${
                  dragActive
                    ? 'border-primary-500 bg-primary-50'
                    : 'border-gray-300 hover:border-gray-400'
                }`}
                onDragEnter={handleDrag}
                onDragLeave={handleDrag}
                onDragOver={handleDrag}
                onDrop={handleDrop}
              >
                <input
                  type="file"
                  accept=".pdf,application/pdf"
                  onChange={(e) => {
                    const selectedFile = e.target.files?.[0]
                    if (selectedFile) {
                      if (selectedFile.type === 'application/pdf') {
                        setFile(selectedFile)
                        setError('')
                      } else {
                        setError('Only PDF files are supported')
                      }
                    }
                  }}
                  className="hidden"
                  id="file-upload"
                />
                <label
                  htmlFor="file-upload"
                  className="cursor-pointer flex flex-col items-center"
                >
                  <svg
                    className="w-12 h-12 text-gray-400 mb-3"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
                    />
                  </svg>
                  {file ? (
                    <span className="text-gray-900 font-medium">{file.name}</span>
                  ) : (
                    <>
                      <span className="text-primary-600 font-medium">Click to upload</span>
                      <span className="text-gray-500 text-sm mt-1">or drag and drop</span>
                      <span className="text-gray-400 text-xs mt-2">PDF files only, max 5MB</span>
                    </>
                  )}
                </label>
              </div>
            </div>

            <div className="flex gap-3">
              <Button
                type="button"
                variant="outline"
                onClick={() => navigate('/dashboard')}
                className="flex-1"
              >
                Cancel
              </Button>
              <Button
                type="submit"
                variant="primary"
                isLoading={uploadResume.isPending}
                disabled={!title || !file}
                className="flex-1"
              >
                Upload Resume
              </Button>
            </div>
          </form>
        </div>
      </main>
    </div>
  )
}
