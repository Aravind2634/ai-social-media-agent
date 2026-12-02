# vpearl_insta_agent_demo frontend

React, Vite and Tailwind CSS frontend for the existing FastAPI service.

## Start the frontend

In PowerShell, from the project root:

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

Open `http://127.0.0.1:5173`. Start FastAPI separately from another PowerShell window:

```powershell
cd backend
.\venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Leave `VITE_API_BASE_URL` blank to use the local Vite proxy or a same-origin deployment. For a separate deployment, set it to the public backend origin, such as `https://your-backend.onrender.com`, in Netlify's build environment. `VITE_API_URL` is also accepted when `VITE_API_BASE_URL` is blank. Set `ALLOWED_ORIGINS` in Render to the Netlify frontend origin, such as `https://your-site.netlify.app`. Use a comma-separated list if you serve the frontend from multiple domains. Keep API keys in the backend environment.

## Build

```powershell
cd frontend
npm run build
```

The UI uses existing company, research, post generation, image generation, post editing, approval, and publish endpoints. The backend has no reject endpoint; Reject is shown as unavailable. Publish responses in dry-run mode are labelled accordingly.

The interface uses a light, responsive pastel design. The Studio can show up to five posts at a time; the current post API does not associate individual drafts with their research sources, so source citations are shown in Research & Trends rather than guessed on post cards. API keys remain backend-managed and are never displayed in the UI.
