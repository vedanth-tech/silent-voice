# SILENTVOICE Live Deployment Checklist

## 1. Environment Variables (Set in Vercel / Netlify Dashboard — NEVER commit secrets)
Add these from **Firebase Console -> Project Settings -> Your Apps -> Web App**:

- `VITE_FIREBASE_API_KEY`
- `VITE_FIREBASE_AUTH_DOMAIN` (`silentvoice-app.firebaseapp.com`)
- `VITE_FIREBASE_PROJECT_ID` (`silentvoice-app`)
- `VITE_FIREBASE_STORAGE_BUCKET` (`silentvoice-app.appspot.com`)
- `VITE_FIREBASE_MESSAGING_SENDER_ID`
- `VITE_FIREBASE_APP_ID`
- `VITE_API_BASE_URL` *(optional — only if hosting the Python Flask API on Render/Cloud Run/Railway)*

## 2. Firebase Authorized Domains
Go to **Firebase Console -> Authentication -> Settings -> Authorized domains** and add:
- Your production Vercel domain (e.g., `silentvoice.vercel.app` or custom domain)
- Or your production Netlify domain (e.g., `silentvoice.netlify.app` or custom domain)
- Keep `localhost` for local development

Also verify:
- **Email/Password** sign-in provider is **Enabled**
- Deploy `firestore.rules` so each user can only access `/users/{uid}`

## 3. HTTPS & Routing
- Vercel and Netlify both enforce automatic HTTPS (required for browser webcam & microphone access).
- `vercel.json` and `netlify.toml` route `/studio` -> `/studio/index.html` and all SPA routes (`/about`, `/features`, `/sign-recognition`, `/hand-detection`, `/face-expression`, `/text-to-speech`, `/speech-to-text`, `/dashboard`, `/profile`, `/login`, `/signup`, `/forgot-password`, `/reset-password`, `/contact`, `/privacy`, `/terms`) -> `/index.html`.

## 4. Security Headers & Caching
Configured in both `vercel.json` and `netlify.toml`:
- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: SAMEORIGIN`
- `Referrer-Policy: strict-origin-when-cross-origin`
- `Permissions-Policy: camera=(self), microphone=(self)`
- `Cross-Origin-Opener-Policy: same-origin-allow-popups`
- `Strict-Transport-Security: max-age=31536000; includeSubDomains`
- `no-cache, no-store` on `/sw.js` and `/reset-password`
- `public, max-age=86400` on `/static/assets/*` and `/model/*`

## 5. Manual CLI Deploy Commands
### Vercel
```bash
npm run build:web
npx vercel login
npx vercel --prod
```
### Netlify
```bash
npm run build:web
npx netlify-cli login
npx netlify-cli deploy --prod --dir=dist
```
