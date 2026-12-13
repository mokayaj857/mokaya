# Frontend Integration Guide (`frontend/` ↔ `backend/`)

## 1. Inspected Frontend Architecture
- **Stack:** React `^19.3.1`, Vite `^8.3.4`, `lucide-react` icons, `oxlint`.
- **Static Data Sources:** Currently driven by `frontend/src/data/portfolioData.js` and local assets in `frontend/src/assets/`.
- **Contact Form Component:** `frontend/src/components/Contact.jsx` manages local state (`name`, `email`, `message`, `submitted`) and currently sets `submitted = true` client-side only.
- **API Client Added (Non-Invasive):** `frontend/src/api/portfolioApi.js` provides typed helpers ready for gradual adoption without altering any visual layout.

---

## 2. Environment Variables & API Base URL
Copy `frontend/.env.example` to `frontend/.env.local` (or configure Vercel project env vars):

```env
# Local Development
VITE_API_BASE_URL=http://localhost:8000/api/v1

# Production
VITE_API_BASE_URL=https://api.mogakamokaya.tech/api/v1
```

Backend CORS (`CORS_ALLOWED_ORIGINS` in `backend/.env`) already permits `http://localhost:5173`, `http://127.0.0.1:5173`, `https://mogakamokaya.tech`, and `https://www.mogakamokaya.tech`.

---

## 3. Response Formats & Image URLs

### Paginated List Response
Endpoints `/projects/`, `/skills/`, `/experience/roles/`, `/experience/milestones/`, `/education/degrees/`, `/education/certifications/` return:

```json
{
  "count": 7,
  "next": null,
  "previous": null,
  "results": [...]
}
```

Unpaginated endpoints (`/skills/categories/`, `/contact/socials/`) return a JSON array directly `[...]`.

### Image URLs
`ProjectImageSerializer` returns `image_url` using `request.build_absolute_uri(obj.image.url)`:
- **Local dev:** `http://localhost:8000/media/projects/2026/12/veria.png`
- **Production:** `https://api.mogakamokaya.tech/media/projects/...`

Components can bind `<img src={img.image_url} alt={img.alt_text || project.title} />` directly without manual URL concatenation.

---

## 4. Contact Form Integration (`Contact.jsx`)
Endpoint: `POST ${VITE_API_BASE_URL}/contact/messages/`

### Request Payload
```json
{
  "name": "Jane Doe",
  "email": "jane@organization.com",
  "subject": "Collaboration Inquiry",
  "message": "Interested in collaborating on a distributed systems project.",
  "website": ""
}
```
- Render a visually hidden (off-screen `aria-hidden="true"` / `tabIndex={-1}`) input bound to `website`. Real visitors leave it blank; bots filling it receive HTTP `400`.

### Success Response (`201 Created`)
```json
{
  "id": 1,
  "name": "Jane Doe",
  "email": "jane@organization.com",
  "subject": "Collaboration Inquiry",
  "created_at": "2026-12-13T09:10:00+03:00"
}
```

---

## 5. Error Handling Matrix
| Status | Cause | Frontend Action (`PortfolioApiError`) |
|---|---|---|
| `400` | Field validation error (`name < 2`, `message < 10`, invalid email, honeypot) | Display `err.fieldErrors` inline under matching field or `err.message`. |
| `429` | Burst/hourly rate limit (`5/min` or `20/hr`) | Disable submit briefly and show `"Too many requests. Please wait before trying again."` |
| `5xx` / Network | Backend offline or `503` | Preserve user input (`formData`), show fallback option to use `mailto:mokayaj857@gmail.com`. |
