export function getErrorMessage(error: unknown, fallback = 'Something went wrong') {
  if (typeof error === 'object' && error && 'data' in error) {
    const data = (error as { data?: unknown }).data
    if (typeof data === 'string' && data.trim()) return data
    if (typeof data === 'object' && data && 'detail' in data) {
      const detail = (data as { detail?: unknown }).detail
      if (typeof detail === 'string') return detail
      if (Array.isArray(detail)) {
        return detail
          .map((item) => {
            if (typeof item === 'string') return item
            if (typeof item === 'object' && item && 'msg' in item) {
              return String((item as { msg: unknown }).msg)
            }
            return null
          })
          .filter(Boolean)
          .join(', ')
      }
    }
  }

  if (error instanceof Error && error.message) return error.message
  return fallback
}
