import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { resumeService } from '@/services/resumes'

/**
 * Hook for fetching user's resumes.
 */
export function useResumes() {
  return useQuery({
    queryKey: ['resumes'],
    queryFn: resumeService.getResumes,
    retry: 1,
  })
}

/**
 * Hook for deleting a resume.
 */
export function useDeleteResume() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (id: number) => resumeService.deleteResume(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['resumes'] })
    },
  })
}

/**
 * Hook for uploading a resume.
 */
export function useUploadResume() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({ title, file }: { title: string; file: File }) =>
      resumeService.uploadResume(title, file),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['resumes'] })
    },
  })
}

/**
 * Hook for generating optimized resume.
 */
export function useGenerateResume() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({
      resumeId,
      jobDescription,
      jobTitle,
    }: {
      resumeId: number
      jobDescription: string
      jobTitle?: string
    }) => resumeService.generateOptimizedResume(resumeId, jobDescription, jobTitle),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['resumes'] })
    },
  })
}

/**
 * Hook for downloading a resume.
 */
export function useDownloadResume() {
  return useMutation({
    mutationFn: (id: number) => resumeService.downloadResume(id),
  })
}
