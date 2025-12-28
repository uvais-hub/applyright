import { useAuth } from '@/hooks/useAuth'
import { Navbar } from '@/components/layout/Navbar'
import { ResumeList } from '@/components/resume/ResumeList'
import { useNavigate } from 'react-router-dom'
import { useRef, useState } from 'react'

export function DashboardPage() {
  const { user } = useAuth()
  const navigate = useNavigate()
  const resumesSectionRef = useRef<HTMLDivElement>(null)
  const [isScrolling, setIsScrolling] = useState(false)

  const handleScrollToResumes = () => {
    setIsScrolling(true)
    resumesSectionRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' })
    setTimeout(() => setIsScrolling(false), 1000)
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Welcome Section */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">
            Welcome{user?.full_name ? `, ${user.full_name}` : ''}!
          </h1>
          <p className="text-gray-600 mt-2">
            Manage your resumes and create AI-optimized versions for your job applications.
          </p>
        </div>

        {/* Quick Actions */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-8">
          <button
            onClick={() => navigate('/dashboard/upload')}
            className="flex items-center gap-4 bg-white rounded-xl shadow-sm border border-gray-200 p-6 hover:shadow-md transition-shadow text-left"
          >
            <div className="w-12 h-12 bg-primary-100 rounded-lg flex items-center justify-center flex-shrink-0">
              <svg className="w-6 h-6 text-primary-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
              </svg>
            </div>
            <div>
              <h2 className="text-lg font-semibold text-gray-900">Upload Resume</h2>
              <p className="text-sm text-gray-600">Add a new resume in PDF format</p>
            </div>
          </button>

          <button
            onClick={handleScrollToResumes}
            className={`flex items-center gap-4 bg-white rounded-xl shadow-sm border border-gray-200 p-6 hover:shadow-md transition-shadow text-left ${isScrolling ? 'ring-2 ring-green-500' : ''}`}
          >
            <div className="w-12 h-12 bg-green-100 rounded-lg flex items-center justify-center flex-shrink-0">
              <svg className="w-6 h-6 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
              </svg>
            </div>
            <div>
              <h2 className="text-lg font-semibold text-gray-900">My Resumes</h2>
              <p className="text-sm text-gray-600">View and manage all your resumes</p>
            </div>
          </button>
        </div>

        {/* Resumes Section */}
        <div ref={resumesSectionRef}>
          <h2 className="text-xl font-bold text-gray-900 mb-4">Your Resumes</h2>
          <ResumeList />
        </div>
      </main>
    </div>
  )
}
