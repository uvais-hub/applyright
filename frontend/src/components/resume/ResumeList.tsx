import { useResumes, useDeleteResume, useDownloadResume } from '@/hooks/useResumes'
import { ResumeCard } from './ResumeCard'
import { EmptyState } from '@/components/ui/EmptyState'
import { Spinner } from '@/components/ui/Spinner'
import { Alert } from '@/components/ui/Alert'
import { useNavigate } from 'react-router-dom'

export function ResumeList() {
  const { data: resumes, isLoading, error, refetch } = useResumes()
  const deleteResume = useDeleteResume()
  const downloadResume = useDownloadResume()
  const navigate = useNavigate()

  const handleView = (id: number) => {
    navigate(`/dashboard/resumes/${id}`)
  }

  const handleDownload = async (id: number) => {
    try {
      const blob = await downloadResume.mutateAsync(id)
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `resume_${id}.pdf`
      document.body.appendChild(a)
      a.click()
      window.URL.revokeObjectURL(url)
      document.body.removeChild(a)
    } catch (err) {
      console.error('Download failed:', err)
    }
  }

  const handleDelete = (id: number) => {
    deleteResume.mutate(id)
  }

  if (isLoading) {
    return (
      <div className="flex justify-center py-12">
        <Spinner size="lg" />
      </div>
    )
  }

  if (error) {
    return (
      <div className="max-w-md mx-auto">
        <Alert
          type="error"
          message="Failed to load resumes. Please try again."
          onClose={() => refetch()}
        />
      </div>
    )
  }

  if (!resumes || resumes.length === 0) {
    return (
      <EmptyState
        icon={
          <svg className="w-16 h-16" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={1.5}
              d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
            />
          </svg>
        }
        title="No resumes yet"
        description="Upload your first resume to get started with AI-powered optimization."
        action={{
          label: 'Upload Resume',
          onClick: () => navigate('/dashboard/upload'),
        }}
      />
    )
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      {resumes.map((resume) => (
        <ResumeCard
          key={resume.id}
          resume={resume}
          onView={handleView}
          onDownload={handleDownload}
          onDelete={handleDelete}
        />
      ))}
    </div>
  )
}
