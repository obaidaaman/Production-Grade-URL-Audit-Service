# Page Pulse — frontend

A single-page Vue 3 app for the Page Pulse URL-audit API: enter a URL, get its
status code, response latency, and page metadata back.

## Stack

- Vue 3 (Composition API, `<script setup>`)
- Vite
- No router, no state library, no CSS framework — the app is one screen and
  doesn't need them.

## Project setup

```sh
npm install
cp .env.example .env   # point VITE_API_BASE_URL at your backend
npm run dev
```

### Build for production

```sh
npm run build
```

## Configuration

The API base URL is read from `VITE_API_BASE_URL` (see `.env.example`).
Set it to wherever the Page Pulse backend is deployed before building for
production.

## Structure

```
src/
  App.vue                  — page shell: header, scan panel, footer
  components/
    PulseTrace.vue          — animated status trace (idle/scanning/result/error)
    ScanForm.vue             — URL input + submit
    ResultPanel.vue          — audit result readout
    ErrorPanel.vue            — error state
  composables/
    useAudit.js               — talks to POST /audit, maps HTTP errors to messages
```
