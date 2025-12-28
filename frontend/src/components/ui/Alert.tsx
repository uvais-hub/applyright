import { useEffect, useState } from 'react'

interface AlertProps {
  type: 'error' | 'success' | 'warning'
  message: string
  onClose?: () => void
  autoClose?: boolean
}

export function Alert({ type, message, onClose, autoClose = true }: AlertProps) {
  const [visible, setVisible] = useState(true)

  const colors = {
    error: 'bg-red-50 text-red-800 border-red-200',
    success: 'bg-green-50 text-green-800 border-green-200',
    warning: 'bg-yellow-50 text-yellow-800 border-yellow-200',
  }

  const icons = {
    error: '✕',
    success: '✓',
    warning: '⚠',
  }

  useEffect(() => {
    if (autoClose) {
      const timer = setTimeout(() => {
        handleClose()
      }, 5000)
      return () => clearTimeout(timer)
    }
  }, [autoClose])

  const handleClose = () => {
    setVisible(false)
    onClose?.()
  }

  if (!visible) return null

  return (
    <div className={`p-4 rounded-lg border ${colors[type]} relative`}>
      <div className="flex items-start gap-3">
        <span className="flex-shrink-0 text-lg">{icons[type]}</span>
        <p className="text-sm flex-1">{message}</p>
        {onClose && (
          <button
            onClick={handleClose}
            className="flex-shrink-0 hover:opacity-70 transition-opacity"
            aria-label="Close"
          >
            <span className="text-lg leading-none">×</span>
          </button>
        )}
      </div>
    </div>
  )
}
