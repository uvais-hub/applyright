import api from './api'
import type { Resume } from '@/types'

export const resumeService = {
  /**
   * Get all resumes for the current user.
   */
  async getResumes(): Promise<Resume[]> {
    const response = await api.get<Resume[]>('/resumes')
    return response.data
  },

  /**
   * Get a specific resume by ID.
   */
  async getResume(id: number): Promise<Resume> {
    const response = await api.get<Resume>(`/resumes/${id}`)
    return response.data
  },

  /**
   * Delete a resume.
   */
  async deleteResume(id: number): Promise<void> {
    await api.delete(`/resumes/${id}`)
  },

  /**
   * Upload a new resume.
   */
  async uploadResume(title: string, file: File): Promise<Resume> {
    const formData = new FormData()
    formData.append('title', title)
    formData.append('file', file)

    const response = await api.post<Resume>('/resumes', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return response.data
  },

  /**
   * Generate an optimized resume.
   */
  async generateOptimizedResume(
    resumeId: number,
    jobDescription: string,
    jobTitle?: string
  ): Promise<Resume> {
    const response = await api.post<Resume>('/resumes/generate', {
      resume_id: resumeId,
      job_description: jobDescription,
      job_title: jobTitle,
    })
    return response.data
  },

  /**
   * Download a resume as PDF.
   */
  async downloadResume(id: number): Promise<Blob> {
    const response = await api.get(`/resumes/${id}/download`, {
      responseType: 'blob',
    })
    return response.data
  },
}
