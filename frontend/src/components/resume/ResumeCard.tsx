import { formatDistanceToNow } from 'date-fns'
import { useState } from 'react'
import type { Resume } from '@/types'
import { Badge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { ConfirmDialog } from '@/components/ui/ConfirmDialog'

interface ResumeCardProps {
  resume: Resume
  onDelete: (id: number) => void
  onView: (id: number) => void
  onDownload: (id: number) => void
}

export function ResumeCard({ resume, onDelete, onView, onDownload }: ResumeCardProps) {
  const [showDeleteDialog, setShowDeleteDialog] = useState(false)

  const hasOptimized = !!resume.optimized_content

  const handleDelete = () => {
    onDelete(resume.id)
    setShowDeleteDialog(false)
  }

  const formatDate = (dateString: string) => {
    try {
      return formatDistanceToNow(new Date(dateString), { addSuffix: true })
    } catch {
      return 'Unknown date'
    }
  }

  const formatFileSize = (bytes: number | null) => {
    if (!bytes) return null
    if (bytes < 1024) return `${bytes} B`
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
  }

  return (
    <>
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-5 hover:shadow-md transition-shadow">
        <div className="flex justify-between items-start mb-3">
          <div className="flex-1 min-w-0">
            <h3 className="font-semibold text-lg text-gray-900 truncate">
              {resume.title}
            </h3>
            <div className="flex items-center gap-2 mt-1">
              <p className="text-sm text-gray-500">
                Created {formatDate(resume.created_at)}
              </p>
              {resume.file_size && (
                <>
                  <span className="text-gray-300">•</span>
                  <p className="text-sm text-gray-500">{formatFileSize(resume.file_size)}</p>
                </>
              )}
            </div>
          </div>

          {hasOptimized ? (
            <Badge variant="success">Optimized</Badge>
          ) : (
            <Badge variant="gray">Original</Badge>
          )}
        </div>

        {resume.job_description && (
          <p className="text-sm text-gray-600 line-clamp-2 mb-4">
            Last optimized for: {resume.job_description.slice(0, 100)}
            {resume.job_description.length > 100 ? '...' : ''}
          </p>
        )}

        <div className="flex items-center gap-2">
          <Button
            variant="outline"
            size="sm"
            onClick={() => onView(resume.id)}
            className="flex-1"
          >
            View Details
          </Button>
          {hasOptimized && (
            <Button
              variant="secondary"
              size="sm"
              onClick={() => onDownload(resume.id)}
              className="flex-1"
            >
              Download PDF
            </Button>
          )}
          <Button
            variant="danger"
            size="sm"
            onClick={() => setShowDeleteDialog(true)}
          >
            Delete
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
    </>
  )
}
