import { useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { Navbar } from '@/components/layout/Navbar'
import { useResumes, useGenerateResume, useDeleteResume, useDownloadResume } from '@/hooks/useResumes'
import { Alert } from '@/components/ui/Alert'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { Badge } from '@/components/ui/Badge'
import { ConfirmDialog } from '@/components/ui/ConfirmDialog'
import { Spinner } from '@/components/ui/Spinner'

export function ResumeDetailsPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const { data: resumes, isLoading, error } = useResumes()
  const generateResume = useGenerateResume()
  const deleteResume = useDeleteResume()
  const downloadResume = useDownloadResume()

  const [jobDescription, setJobDescription] = useState('')
  const [jobTitle, setJobTitle] = useState('')
  const [showDeleteDialog, setShowDeleteDialog] = useState(false)
  const [formError, setFormError] = useState('')

  const resume = resumes?.find((r) => r.id === Number(id))

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <div className="flex justify-center py-12">
          <Spinner size="lg" />
        </div>
      </div>
    )
  }

  if (error || !resume) {
    return (
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <main className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <Alert
            type="error"
            message={error ? 'Failed to load resume details.' : 'Resume not found.'}
            onClose={() => navigate('/dashboard')}
          />
        </main>
      </div>
    )
  }

  const hasOptimized = !!resume.optimized_content

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault()
    setFormError('')

    if (!jobDescription.trim()) {
      setFormError('Please enter a job description')
      return
    }

    try {
      await generateResume.mutateAsync({
        resumeId: resume.id,
        jobDescription: jobDescription.trim(),
        jobTitle: jobTitle.trim() || undefined,
      })
      setJobDescription('')
      setJobTitle('')
    } catch (err: any) {
      setFormError(err.response?.data?.detail || 'Failed to generate optimized resume.')
    }
  }

  const handleDownload = async () => {
    try {
      const blob = await downloadResume.mutateAsync(resume.id)
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `${resume.title}_optimized.pdf`
      document.body.appendChild(a)
      a.click()
      window.URL.revokeObjectURL(url)
      document.body.removeChild(a)
    } catch (err) {
      console.error('Download failed:', err)
    }
  }

  const handleDelete = () => {
    deleteResume.mutate(resume.id, {
      onSuccess: () => {
        navigate('/dashboard')
      },
    })
  }

  const apiError = generateResume.error as any
  const generateErrorMessage = apiError?.response?.data?.detail || apiError?.message || ''

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      <main className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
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
          {/* Title Section */}
          <div className="flex justify-between items-start mb-6">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">{resume.title}</h1>
              <p className="text-sm text-gray-500 mt-1">
                Uploaded {new Date(resume.created_at).toLocaleDateString()}
              </p>
            </div>
            <div className="flex gap-2">
              {hasOptimized ? (
                <Badge variant="success">Optimized</Badge>
              ) : (
                <Badge variant="gray">Original</Badge>
              )}
            </div>
          </div>

          {/* Token Usage */}
          {resume.token_usage && (
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-6">
              <p className="text-sm text-blue-800">
                <strong>Token Usage:</strong> {resume.token_usage.toLocaleString()} tokens
              </p>
            </div>
          )}

          {/* Job Description from Last Generation */}
          {resume.job_description && (
            <div className="bg-gray-50 rounded-lg p-4 mb-6">
              <h3 className="font-medium text-gray-900 mb-2">Last Optimized For:</h3>
              <p className="text-sm text-gray-700 whitespace-pre-wrap">{resume.job_description}</p>
            </div>
          )}

          {/* Generate Optimized Resume Form */}
          {!hasOptimized ? (
            <div className="border-t border-gray-200 pt-6">
              <h2 className="text-lg font-semibold text-gray-900 mb-4">Generate AI-Optimized Resume</h2>
              <p className="text-sm text-gray-600 mb-4">
                Paste the job description below and we'll optimize your resume for this specific role.
              </p>

              {(generateErrorMessage || formError) && (
                <Alert
                  type="error"
                  message={generateErrorMessage || formError}
                  onClose={() => {
                    setFormError('')
                    generateResume.reset()
                  }}
                />
              )}

              <form onSubmit={handleGenerate} className="space-y-4">
                <Input
                  label="Job Title (Optional)"
                  type="text"
                  id="jobTitle"
                  value={jobTitle}
                  onChange={(e) => setJobTitle(e.target.value)}
                  placeholder="e.g., Senior Software Engineer"
                />

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Job Description <span className="text-red-500">*</span>
                  </label>
                  <textarea
                    id="jobDescription"
                    rows={8}
                    value={jobDescription}
                    onChange={(e) => setJobDescription(e.target.value)}
                    placeholder="Paste the full job description here..."
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg shadow-sm focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500 resize-y"
                    required
                  />
                </div>

                <Button
                  type="submit"
                  variant="primary"
                  isLoading={generateResume.isPending}
                  disabled={!jobDescription.trim()}
                  className="w-full"
                >
                  Generate Optimized Resume
                </Button>
              </form>
            </div>
          ) : (
            <div className="border-t border-gray-200 pt-6">
              <div className="flex items-center gap-3 mb-4">
                <div className="w-10 h-10 bg-green-100 rounded-full flex items-center justify-center">
                  <svg className="w-6 h-6 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                  </svg>
                </div>
                <div>
                  <h2 className="text-lg font-semibold text-gray-900">Resume Optimized!</h2>
                  <p className="text-sm text-gray-600">Your optimized resume is ready for download.</p>
                </div>
              </div>

              <div className="flex gap-3">
                <Button
                  variant="primary"
                  onClick={handleDownload}
                  isLoading={downloadResume.isPending}
                  className="flex-1"
                >
                  Download Optimized PDF
                </Button>
                <Button
                  variant="outline"
                  onClick={() => {
                    setJobDescription('')
                    setJobTitle('')
                  }}
                  className="flex-1"
                >
                  Create Another Version
                </Button>
              </div>
            </div>
          )}

          {/* Danger Zone */}
          <div className="border-t border-gray-200 mt-6 pt-6">
            <h3 className="text-sm font-medium text-red-600 mb-3">Danger Zone</h3>
            <Button
              variant="danger"
              size="sm"
              onClick={() => setShowDeleteDialog(true)}
            >
              Delete Resume
            </Button>
          </div>
        </div>

        <ConfirmDialog
          open={showDeleteDialog}
          title="Delete Resume"
          message={`Are you sure you want to delete "${resume.title}"? This action cannot be undone.`}
          confirmLabel="Delete"
          variant="danger"
          onConfirm={handleDelete}
          onCancel={() => setShowDeleteDialog(false)}
        />
      </main>
    </div>
  )
}
