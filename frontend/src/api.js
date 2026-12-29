// All calls to the backend go through this file.
// Example: const hospitals = await api.get('/hospitals')
//          await api.patch('/ambulances/A01', { status: 'busy' })

const API_URL = import.meta.env.VITE_API_URL ?? 'http://127.0.0.1:8000'

async function request(method, path, body) {
  let response
  try {
    response = await fetch(API_URL + path, {
      method,
      headers: body === undefined ? {} : { 'Content-Type': 'application/json' },
      body: body === undefined ? undefined : JSON.stringify(body),
    })
  } catch {
    throw new Error("Can't reach the backend. Is it running?")
  }

  const data = await response.json().catch(() => null)
  if (!response.ok) {
    // FastAPI sends a text for our own errors and a list when the input is invalid
    const detail = data?.detail
    const message = Array.isArray(detail)
      ? detail.map((problem) => `${problem.loc.at(-1)}: ${problem.msg}`).join(', ')
      : detail
    throw new Error(message || `Request failed (${response.status})`)
  }
  return data
}

export const api = {
  get: (path) => request('GET', path),
  post: (path, body) => request('POST', path, body),
  patch: (path, body) => request('PATCH', path, body),
}