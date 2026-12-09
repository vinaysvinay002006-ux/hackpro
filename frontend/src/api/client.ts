const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api/v1'

export function getStoredToken(): string | null {
  return localStorage.getItem('athletix_token')
}

export function setStoredSession(token: string, user: unknown): void {
  localStorage.setItem('athletix_token', token)
  localStorage.setItem('athletix_user', JSON.stringify(user))
}

export function clearStoredSession(): void {
  localStorage.removeItem('athletix_token')
  localStorage.removeItem('athletix_user')
}

export async function apiRequest<T = any>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  const token = getStoredToken()
  const headers: Record<string, string> = {
    ...(options.headers as Record<string, string> | undefined),
  }
  if (!(options.body instanceof FormData) && !headers['Content-Type']) {
    headers['Content-Type'] = 'application/json'
  }
  if (token) {
    headers['Authorization'] = `Bearer ${token}`
  }

  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  })

  if (!res.ok) {
    let detail = `Request failed (${res.status})`
    try {
      const err = await res.json()
      detail = err.detail || err.message || detail
    } catch {
      // keep fallback detail
    }
    throw new Error(detail)
  }

  const contentType = res.headers.get('content-type') || ''
  if (contentType.includes('application/json')) {
    return (await res.json()) as T
  }
  return (await res.text()) as unknown as T
}

export function getPublicPassportQrUrl(passportCode: string): string {
  return `${API_BASE}/passports/public/${encodeURIComponent(passportCode)}/qr`
}
