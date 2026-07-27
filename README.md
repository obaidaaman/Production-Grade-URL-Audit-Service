# Production-Grade URL Audit Service

A highly concurrent, resilient backend service that audits given URLs. Built with FastAPI, the service fetches the target URL, follows redirects, measures response time, and extracts SEO metadata like titles and descriptions. It leverages Redis for caching and rate limiting to ensure high performance and stability under load.

---

## Features

- **Fast & Async:** Built on FastAPI and HTTPX for non-blocking IO.
- **Resilient:** Implements timeouts, circuit breakers, and fallback logic if Redis goes down.
- **Caching:** Automatically caches successful audit results to handle burst traffic gracefully.
- **Rate Limiting:** IP-based rate limiting (10 requests/minute) using Slowapi.
- **Structured Logging:** Uses Structlog with request correlation IDs for easy debugging.

---

## Getting Started

### Prerequisites
- Python 3.11+
- Redis Server (local or remote)

### Installation

1. **Clone the repository and enter the backend directory:**
   ```bash
   cd Production-Grade-URL-Audit-Service/backend
   ```

2. **Install dependencies using `uv` or `pip`:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up Environment Variables:**
   Create a `.env` file based on `.env.example`:
   ```env
   ENV=development
   REDIS_URL=redis://localhost:6379
   FRONTEND_URL=http://localhost:5173
   ```

4. **Run the server:**
   ```bash
   uvicorn main:app --reload
   ```
   The API will be available at `http://localhost:8000`. API documentation is automatically generated at `http://localhost:8000/docs`.

---

## API Contract

The service exposes the following endpoints.

### 1. Health Check
Checks if the API is running and accepting traffic.

- **URL:** `/`
- **Method:** `GET`
- **Rate Limit:** 10 requests / minute

**Success Response (200 OK):**
```json
{
  "status": "ok",
  "message": "Service is running"
}
```

---

### 2. Audit URL
Fetches and audits a given URL. Results are cached for 5 minutes.

- **URL:** `/audit`
- **Method:** `POST`
- **Content-Type:** `application/json`
- **Rate Limit:** 10 requests / minute

#### Request Body
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `url` | string | Yes | A valid, fully qualified HTTP or HTTPS URL. |

**Example Request:**
```json
{
  "url": "https://example.com"
}
```

#### Success Response (200 OK)
| Field | Type | Description |
|-------|------|-------------|
| `url` | string | The original requested URL. |
| `final_url` | string | The URL after following any redirects. |
| `status_code` | integer | The HTTP status code returned by the target URL. |
| `response_time_ms` | float | Time taken to fetch the URL in milliseconds. |
| `title` | string \| null | The content of the `<title>` HTML tag (if available). |
| `meta_description`| string \| null | The content of the `<meta name="description">` tag (if available). |
| `content_length` | integer | Size of the response body in bytes. |
| `content_type` | string | The `Content-Type` header from the target URL. |
| `encoding` | string | Character encoding of the response. |
| `server` | string | The `Server` header from the target URL. |
| `timestamp` | string | ISO-8601 timestamp of when the audit occurred. |
| `redirected` | integer | `1` if redirects were followed, `0` otherwise. |

**Example Response:**
```json
{
  "url": "https://example.com",
  "final_url": "https://example.com/",
  "status_code": 200,
  "response_time_ms": 142.3,
  "title": "Example Domain",
  "meta_description": null,
  "content_length": 1256,
  "content_type": "text/html; charset=UTF-8",
  "encoding": "UTF-8",
  "server": "ECS",
  "timestamp": "2023-10-27T10:00:00Z",
  "redirected": 0
}
```

#### Error Responses

**422 Unprocessable Entity (Validation Error)**
Occurs if the provided URL string is malformed or missing the `http/https` scheme.
```json
{
  "detail": [
    {
      "loc": ["body", "url"],
      "msg": "invalid or missing URL scheme",
      "type": "value_error.url.scheme"
    }
  ]
}
```

**429 Too Many Requests (Rate Limit Exceeded)**
Occurs if you exceed 10 requests per minute from a single IP.
```json
{
  "error": "Rate limit exceeded: 10 per 1 minute"
}
```

**502 Bad Gateway (Target Unreachable)**
Occurs if the target URL refuses the connection, is unreachable, or returns an HTTP error state.
```json
{
  "detail": "Failed to connect to the target server."
}
```

**504 Gateway Timeout**
Occurs if the target URL does not respond within the 10-second fetch timeout.
```json
{
  "detail": "The target URL took too long to respond."
}
```
