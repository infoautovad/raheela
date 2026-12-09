const API = '/api'

export class ApiError extends Error {
  constructor(message, status) {
    super(message)
    this.status = status
  }
}

/** Talks to the FastAPI backend. Sends the session cookie and surfaces server errors. */
export async function api(path, opts = {}) {
  const options = { credentials: 'include', ...opts }
  if (options.body && !(options.body instanceof FormData)) {
    options.headers = { 'Content-Type': 'application/json', ...(options.headers || {}) }
    options.body = JSON.stringify(options.body)
  }
  let response
  try {
    response = await fetch(API + path, options)
  } catch {
    throw new ApiError('Cannot reach the server. Start the backend and try again.', 0)
  }
  const data = await response.json().catch(() => ({}))
  if (!response.ok) {
    throw new ApiError(data.error || `Request failed (${response.status})`, response.status)
  }
  return data
}

export function asList(data) {
  return Array.isArray(data) ? data : []
}
