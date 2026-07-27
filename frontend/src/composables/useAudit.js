import { ref } from 'vue'

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'

function messageFor(status, body) {
  switch (status) {
    case 422:
      return "That doesn't look like a valid URL. Include the scheme, e.g. https://example.com"
    case 429:
      return 'Too many scans from this connection. Wait a moment and try again.'
    case 502:
      return 'The target server refused the connection or sent back a bad response.'
    case 504:
      return "The target didn't respond within the timeout window."
    case 500:
      return 'Something went wrong while scanning. Try again.'
    default:
      if (typeof body?.detail === 'string' && body.detail) return body.detail
      return `The scan failed (HTTP ${status}).`
  }
}

export function useAudit() {
  const status = ref('idle') // idle | loading | success | error
  const result = ref(null)
  const error = ref(null)

  async function scan(url) {
    status.value = 'loading'
    error.value = null
    result.value = null

    let response
    try {
      response = await fetch(`${API_BASE}/audit`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url }),
      })
    } catch {
      status.value = 'error'
      error.value = "Can't reach the Page Pulse API right now."
      return
    }

    let body = null
    try {
      body = await response.json()
    } catch {
      body = null
    }

    if (!response.ok) {
      status.value = 'error'
      error.value = messageFor(response.status, body)
      return
    }

    result.value = body
    status.value = 'success'
  }

  function reset() {
    status.value = 'idle'
    result.value = null
    error.value = null
  }

  return { status, result, error, scan, reset }
}
