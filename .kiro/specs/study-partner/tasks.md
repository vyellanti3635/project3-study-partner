# Implementation Plan: StudyPartner

## Overview

This plan walks a single student-developer from an empty folder to a deployed, graded capstone in twelve sequential phases. The build order follows the dependency graph implied by the design: scaffold first, then the server bottom-up (db, auth, resources), then the client (auth shell, then pages), then the cross-cutting concerns (styling, PWA, prod build), then deploy, then submit. Every task is small enough to finish in one focused sitting; every task lists the exact files it touches and the requirement IDs it satisfies, so progress can be tracked end-to-end against the rubric.

## Tasks

### Phase 0 — Repo Scaffold and Wireframe Archive

- [x] 0.1 Initialize the monorepo at the project root
  - Create `package.json` with `private: true`, the `workspaces: ["client", "server"]` field, and the workspace scripts (`dev`, `dev:client`, `dev:server`, `build`, `start`, `test`) shown in design.md. Add `npm-run-all` as a root devDependency. Run `npm install` once so `package-lock.json` is generated at the root.
  - Files: `package.json`, `package-lock.json`
  - Requirements: 15.1

- [x] 0.2 Add root-level config files
  - Write `.gitignore` (covers `node_modules/`, `dist/`, `.env`, `.DS_Store`, `*.log`, `coverage/`), `.nvmrc` pinned to `20`, and `.editorconfig` for consistent line endings. Add an empty `README.md` placeholder so the repo root is not blank.
  - Files: `.gitignore`, `.nvmrc`, `.editorconfig`, `README.md`
  - Requirements: 15.1, 15.6

- [x] 0.3 Write `.env.example` documenting required variables
  - List `NODE_ENV`, `PORT`, `SESSION_SECRET`, `MONGODB_URI`, and `VITE_APP_NAME` with no real values (just hints). Mirror the format shown in design.md "Configuration File Format".
  - Files: `.env.example`
  - Requirements: 15.6, 14.2

- [x] 0.4 Archive the existing wireframes under `docs/wireframes/`
  - Move (or copy, if they live elsewhere on disk) the seven wireframe HTML files into `docs/wireframes/`: `landing.html`, `signup.html`, `login.html`, `dashboard.html`, `my-tasks.html`, `add-task.html`, `edit-task.html`. Add a one-paragraph `docs/wireframes/README.md` clarifying these are read-only design references and are not served by the running app.
  - Files: `docs/wireframes/*.html`, `docs/wireframes/README.md`
  - Requirements: 15.4

- [x] 0.5 Initialize git and make the first commit
  - Run `git init`, stage everything created so far, and commit with a message like `chore: scaffold monorepo and archive wireframes`. Do not push yet; remote setup happens in Phase 11.
  - Files: (git metadata only)
  - Requirements: 15.1, 15.2
  - Depends on: 0.1, 0.2, 0.3, 0.4

### Phase 1 — Backend Foundation

- [x] 1.1 Bootstrap the `server/` workspace
  - Create `server/package.json` with scripts `dev` (tsx watch), `build` (tsc), `start` (node dist), and `test` (vitest). Install runtime deps: `express`, `mongoose`, `express-session`, `connect-mongo`, `bcrypt`, `helmet`, `express-mongo-sanitize`, `express-rate-limit`, `pino`, `pino-http`, `zod`, `dotenv`. Install dev deps: `typescript`, `tsx`, `vitest`, `supertest`, `mongodb-memory-server`, `@types/*`. Add `tsconfig.json` targeting Node 20.
  - Files: `server/package.json`, `server/tsconfig.json`
  - Requirements: 14.2

- [x] 1.2 Add the env loader and Zod-validated config module
  - Create `server/src/config/env.ts` that loads `.env`, parses `process.env` through a Zod schema covering `NODE_ENV`, `PORT`, `SESSION_SECRET` (min 32 chars), and `MONGODB_URI`, and exits the process with a clear message if any are missing or malformed. Export the parsed `env` object as the single source of truth.
  - Files: `server/src/config/env.ts`, `server/.env` (gitignored, local only)
  - Requirements: 14.2, 15.6
  - Depends on: 1.1

- [x] 1.3 Add the Mongoose connection helper
  - Create `server/src/config/db.ts` exporting `connectDb()` which calls `mongoose.connect(env.MONGODB_URI)`, sets `mongoose.set('strictQuery', true)`, and logs the connection event. Handle connection errors by logging and re-throwing so the caller can decide whether to exit.
  - Files: `server/src/config/db.ts`
  - Requirements: 14.3
  - Depends on: 1.2

- [x] 1.4 Build the Express app factory
  - Create `server/src/app.ts` exporting `createApp()` that wires helmet, `express.json()`, `express-mongo-sanitize`, `pino-http`, the (yet-to-be-added) session middleware, the API router placeholder, the `notFound` handler, and the `errorHandler`. Keep it framework-only — no listen call here. Set `app.set('trust proxy', 1)` when `NODE_ENV === 'production'`.
  - Files: `server/src/app.ts`
  - Requirements: 13.2, 13.4
  - Depends on: 1.2

- [x] 1.5 Add the entrypoint and process bootstrap
  - Create `server/src/index.ts` that calls `connectDb()`, then `createApp()`, then `app.listen(env.PORT)`. Wire SIGTERM/SIGINT handlers to close the HTTP server and the Mongoose connection cleanly. Add `dist/` to `server/.gitignore`.
  - Files: `server/src/index.ts`, `server/.gitignore`
  - Requirements: 14.2
  - Depends on: 1.3, 1.4

- [x] 1.6 Implement the central error middleware and `AppError` class
  - Create `server/src/lib/httpErrors.ts` (the `AppError` class with `status`, `message`, `fields`) and `server/src/middleware/errorHandler.ts` matching the pseudocode in design.md (handles `AppError`, Mongoose `ValidationError`, duplicate-key `E11000`, and falls through to a 500 with a generic message). Also create `server/src/middleware/notFound.ts` returning 404 in the standard envelope.
  - Files: `server/src/lib/httpErrors.ts`, `server/src/middleware/errorHandler.ts`, `server/src/middleware/notFound.ts`
  - Requirements: 1.5, 4.3, 5.4
  - Depends on: 1.4

- [x] 1.7 Implement the API response envelope helpers
  - Create `server/src/lib/apiResponse.ts` exporting `ok(data, meta?)` and `err(message, fields?)` that produce the `{ success, data, error, meta? }` shape defined in design.md. These will be used by every controller.
  - Files: `server/src/lib/apiResponse.ts`
  - Requirements: 6.9

- [x] 1.8 Configure pino logging
  - Create `server/src/lib/logger.ts` exporting a configured `pino` logger (pretty-print in dev, JSON in prod). Wire it into `pino-http` in `app.ts`. Make sure no log line ever includes `password`, `passwordHash`, or `MONGODB_URI`.
  - Files: `server/src/lib/logger.ts`
  - Requirements: 1.7, 16.10
  - Depends on: 1.4

- [x] 1.9 Smoke-test the server locally
  - Add a temporary `GET /api/health` route that returns `ok({ status: 'up' })`. Run `npm run dev:server` and verify the server starts, connects to Atlas, responds 200 to `curl localhost:4000/api/health`. Then remove the temporary route. This is just a checkpoint that Phase 1 plumbing works.
  - Files: (temporary edit to `server/src/app.ts`)
  - Requirements: 14.2
  - Depends on: 1.5

### Phase 2 — Auth API and Session Middleware

- [x] 2.1 Define the User Mongoose model
  - Create `server/src/models/User.ts` matching the schema in design.md: `name` (1-100, trimmed), `email` (lowercased, regex-validated, unique index), `passwordHash` (required). Add a `toJSON` transform that strips `passwordHash` and renames `_id` to `id`. Confirm the unique index on `email` is declared.
  - Files: `server/src/models/User.ts`
  - Requirements: 1.2, 1.7, 16.10

- [x] 2.2 Configure express-session + connect-mongo
  - Create `server/src/middleware/session.ts` exporting the session middleware configured exactly as design.md specifies: name `sp.sid`, `resave: false`, `saveUninitialized: false`, `rolling: true`, MongoStore with `ttl` 7 days and `touchAfter: 60`, cookie `httpOnly: true`, `secure: NODE_ENV === 'production'`, `sameSite: 'lax'`, `maxAge: 7d`. Mount it in `app.ts` before the API router.
  - Files: `server/src/middleware/session.ts`
  - Requirements: 2.5, 2.6, 13.2
  - Depends on: 1.4, 2.1

- [x] 2.3 Augment Express types for `req.session.userId`
  - Create `server/src/types/express.d.ts` augmenting the `express-session` `SessionData` interface with `userId?: string`. Reference it from `tsconfig.json`'s `include`.
  - Files: `server/src/types/express.d.ts`
  - Requirements: 4.2
  - Depends on: 2.2

- [x] 2.4 Implement the `requireAuth` middleware
  - Create `server/src/middleware/requireAuth.ts` matching the design.md sketch: returns 401 with the standard envelope when `req.session.userId` is absent, otherwise calls `next()`.
  - Files: `server/src/middleware/requireAuth.ts`
  - Requirements: 4.2, 3.4

- [x] 2.5 Add the Zod request-validator factory
  - Create `server/src/middleware/validate.ts` matching the `validate(schema)` helper in design.md. On parse failure it returns 400 with field-level errors mapped from `ZodIssue.path.join('.')`. On success it overwrites `req.body` with the parsed (typed) data so handlers receive coerced values.
  - Files: `server/src/middleware/validate.ts`
  - Requirements: 1.5, 5.4, 16.10

- [x] 2.6 Define the shared auth Zod schemas
  - Create `client/src/schemas/auth.schema.ts` with `signupSchema` (name, email, password >= 8, confirmPassword matching) and `loginSchema` (email, password). The server will import these via the relative path `../../client/src/schemas/auth.schema.ts`. Export inferred TypeScript types alongside.
  - Files: `client/src/schemas/auth.schema.ts`
  - Requirements: 1.4, 1.5, 2.1

- [x] 2.7 Add the auth rate-limit middleware
  - Create `server/src/middleware/rateLimit.ts` exporting `authRateLimiter` configured for 10 requests per 15 minutes per IP via `express-rate-limit`. Returns 429 with the standard envelope when exceeded. Will be mounted only on `/api/auth/login` and `/api/auth/signup`.
  - Files: `server/src/middleware/rateLimit.ts`
  - Requirements: 2.7

- [x] 2.8 Implement the auth controller — signup
  - In `server/src/controllers/auth.controller.ts`, add `signup`: hash the password with `bcrypt.hash(password, 12)`, create the User, set `req.session.userId = String(user._id)`, return 201 with `{ user: { id, name, email } }`. Handle the `E11000` duplicate-email case as 409 "Email is already in use" via the existing error middleware.
  - Files: `server/src/controllers/auth.controller.ts`
  - Requirements: 1.2, 1.3, 1.7
  - Depends on: 2.1, 2.2, 2.5, 2.6

- [x] 2.9 Implement the auth controller — login
  - Add `login` to the same controller: look up user by email, `bcrypt.compare` the password, on mismatch return 401 with the generic message "Incorrect email or password" (do not reveal which field was wrong). On success, set `req.session.userId` and return 200 with the user envelope.
  - Files: `server/src/controllers/auth.controller.ts`
  - Requirements: 2.2, 2.3
  - Depends on: 2.8

- [x] 2.10 Implement the auth controller — logout
  - Add `logout`: call `req.session.destroy()` and `res.clearCookie('sp.sid')`, return 204. If no session exists, still return 204 (idempotent client-side, even if the server-side property of "first call only succeeds" is what matters).
  - Files: `server/src/controllers/auth.controller.ts`
  - Requirements: 3.1, 3.2
  - Depends on: 2.9

- [x] 2.11 Implement `GET /api/auth/me` (always 200)
  - Add `me`: if `req.session.userId` is set, look up the user and return `200 { user: { id, name, email } }`. If not set, return `200 { user: null }`. Never 401 here — the AuthProvider relies on the always-200 contract (Gate 2 decision D).
  - Files: `server/src/controllers/auth.controller.ts`
  - Requirements: 2.4
  - Depends on: 2.10

- [x] 2.12 Mount the auth router
  - Create `server/src/routes/auth.routes.ts` wiring `POST /signup` (with rate limit + validate(signupSchema)), `POST /login` (with rate limit + validate(loginSchema)), `POST /logout` (with requireAuth), and `GET /me` to the controller methods. Mount it under `/api/auth` in `app.ts`.
  - Files: `server/src/routes/auth.routes.ts`, `server/src/app.ts`
  - Requirements: 1.1, 2.1, 3.1, 2.4
  - Depends on: 2.7, 2.11

- [x] 2.13 Manual smoke test of the auth API
  - Using `curl` or Postman with cookie persistence, run: signup with a new email → expect 201 + Set-Cookie; `me` → expect 200 with the user; logout → expect 204; `me` again → expect 200 with `user: null`; login with the same credentials → expect 200; signup with the same email a second time → expect 409. Document any deviations and fix before proceeding.
  - Files: (none — verification only)
  - Requirements: 1.2, 1.3, 2.2, 2.3, 2.4, 3.2
  - Depends on: 2.12

### Phase 3 — Tasks, Subjects, and Profile API

- [x] 3.1 Define the Subject Mongoose model
  - Create `server/src/models/Subject.ts` with `userId` (ref User, required, indexed), `name` (1-50, trimmed), and the compound index `{ userId: 1, name: 1 }` with `collation: { locale: 'en', strength: 2 }` for case-insensitive uniqueness per user.
  - Files: `server/src/models/Subject.ts`
  - Requirements: 8.2, 8.3

- [x] 3.2 Define the Task Mongoose model
  - Create `server/src/models/Task.ts` with `userId`, `subjectId`, `title` (1-200, trimmed), `notes` (optional, max 1000), `dueDate` (Date, required), `priority` enum, `status` enum. Add the three indexes from design.md: `(userId, dueDate)`, `(userId, subjectId)`, `(userId, status)`.
  - Files: `server/src/models/Task.ts`
  - Requirements: 5.1, 5.2, 6.1, 9.3, 9.5

- [x] 3.3 Define the shared Zod schemas for subjects and tasks
  - Create `client/src/schemas/subject.schema.ts` (`subjectCreateSchema`: name 1-50) and `client/src/schemas/task.schema.ts` (`taskCreateSchema` per design.md, plus a `taskUpdateSchema` that wraps every field in `.optional()` for PATCH semantics). Export inferred types.
  - Files: `client/src/schemas/subject.schema.ts`, `client/src/schemas/task.schema.ts`
  - Requirements: 5.1, 5.4, 6.3, 8.2

- [x] 3.4 Define the shared Zod schemas for the user profile flows
  - Create `client/src/schemas/user.schema.ts` with `profileUpdateSchema` (`name?`, `email?`, `currentPassword?` — required when email present, enforced via `superRefine`) and `passwordChangeSchema` (`currentPassword`, `newPassword` >= 8, `confirmPassword` matching).
  - Files: `client/src/schemas/user.schema.ts`
  - Requirements: 16.3, 16.4, 16.7

- [x] 3.5 Implement the subject controller and router
  - Create `server/src/controllers/subjects.controller.ts` with `list` (returns user-scoped subjects) and `create` (creates the subject; on `E11000` duplicate-key, fetches the existing one and returns 409 with that record's data, per Req 8.3 and the API table). Wire `server/src/routes/subjects.routes.ts` for `GET /` and `POST /`, both behind `requireAuth`. Mount under `/api/subjects`.
  - Files: `server/src/controllers/subjects.controller.ts`, `server/src/routes/subjects.routes.ts`, `server/src/app.ts`
  - Requirements: 8.1, 8.2, 8.3, 8.5
  - Depends on: 3.1, 3.3, 2.4, 2.5

- [x] 3.6 Implement the task controller — create
  - In `server/src/controllers/tasks.controller.ts`, add `create`: re-validate via the validate middleware, also verify the `subjectId` belongs to the current user (else 400 "Invalid subject"), insert the task with `userId = req.session.userId`, return 201 with the task. Wire `POST /api/tasks` in the router with `requireAuth + validate(taskCreateSchema)`.
  - Files: `server/src/controllers/tasks.controller.ts`, `server/src/routes/tasks.routes.ts`
  - Requirements: 5.2, 5.4, 5.5
  - Depends on: 3.2, 3.3

- [x] 3.7 Implement the task controller — list with pagination, filter, search, sort
  - Add `list`: parse query params `page` (default 1), `limit` (default 6, capped at 50), `subjectId`, `q`, `sort`, `status`. Build the Mongo filter scoped to `userId`, optional subject, optional status, optional case-insensitive title regex from `q`. Apply the sort map (Due Date asc, Priority High→Low, Subject A→Z, Status). Return `{ data, meta: { total, page, limit } }` using `Task.countDocuments` + `.find().sort().skip().limit()`. Wire `GET /api/tasks`.
  - Files: `server/src/controllers/tasks.controller.ts`, `server/src/routes/tasks.routes.ts`
  - Requirements: 6.1, 6.8, 6.9, 7.2, 7.3, 7.4
  - Depends on: 3.6

- [x] 3.8 Implement the task controller — get by id, update, delete
  - Add `getById`, `update` (PATCH semantics — only the fields present in the body are applied; re-validate `subjectId` ownership if changed), and `remove`. Each must scope the query by `{ _id, userId: req.session.userId }` so cross-user access yields 404 (Req 4.3). Wire `GET /:id`, `PATCH /:id` (with `validate(taskUpdateSchema)`), `DELETE /:id`.
  - Files: `server/src/controllers/tasks.controller.ts`, `server/src/routes/tasks.routes.ts`
  - Requirements: 4.3, 4.4, 6.2, 6.3, 6.4, 6.5, 6.7
  - Depends on: 3.7

- [x] 3.9 Implement the dashboard endpoints — `today`, `upcoming`, `stats`
  - Add three controller methods. `today`: tasks where `dueDate` is between local-midnight-today and tomorrow AND status != Completed. `upcoming`: next 5 by `dueDate` asc, dueDate > today, status != Completed. `stats`: `{ total, dueToday, completed, subjects, weeklyProgress }` where `weeklyProgress` is an array of `{ subjectId, name, percent }` for the current ISO week (omit subjects with zero tasks). Wire `GET /api/tasks/today`, `/api/tasks/upcoming`, `/api/tasks/stats` (route order matters — these must come before `GET /:id`).
  - Files: `server/src/controllers/tasks.controller.ts`, `server/src/routes/tasks.routes.ts`
  - Requirements: 9.1, 9.2, 9.3, 9.4, 9.5
  - Depends on: 3.8

- [x] 3.10 Implement the user profile controller — update profile
  - Create `server/src/controllers/user.controller.ts` with `updateProfile`: accept `name?` and `email?`. If `email` differs from current, require `currentPassword` and verify with bcrypt (else 401). On email collision with a different user, 409. Return the updated user. Wire `PATCH /api/user/profile` with `requireAuth + validate(profileUpdateSchema)`.
  - Files: `server/src/controllers/user.controller.ts`, `server/src/routes/user.routes.ts`, `server/src/app.ts`
  - Requirements: 16.2, 16.3, 16.4, 16.5
  - Depends on: 3.4

- [x] 3.11 Implement the user profile controller — change password
  - Add `changePassword` to the same controller: verify `currentPassword` via bcrypt (else 401 "Current password is incorrect"), enforce `newPassword` >= 8 and `confirmPassword` match (handled by the Zod schema), re-hash with cost 12, save. Keep the existing session intact (do not destroy or rotate). Wire `PATCH /api/user/password` with `requireAuth + validate(passwordChangeSchema)`. Return 204.
  - Files: `server/src/controllers/user.controller.ts`, `server/src/routes/user.routes.ts`
  - Requirements: 16.7, 16.8, 16.9, 16.10
  - Depends on: 3.10

- [x] 3.12 Backend checkpoint — manual end-to-end exercise
  - With cookie-persistent curl: signup → create subject → create task → list tasks (verify pagination meta) → patch task title → toggle status to Completed → fetch `/api/tasks/stats` (verify `completed` increments) → delete task → patch profile email (with currentPassword) → change password → login again with the new password. Verify each response shape matches the API table. Fix any deviation before moving on.
  - Files: (verification only)
  - Requirements: 1.2, 5.2, 6.1, 6.3, 6.4, 6.5, 8.2, 9.2, 16.3, 16.7
  - Depends on: 3.11

### Phase 4 — Frontend Scaffold

- [ ] 4.1 Bootstrap the `client/` workspace with Vite
  - Run `npm create vite@latest client -- --template react-ts` and merge into the monorepo. Add deps: `react-router-dom`, `axios`, `@tanstack/react-query`, `react-hook-form`, `@hookform/resolvers`, `zod`, `bootstrap`, `sass`, `vite-plugin-pwa`. Confirm `npm run dev:client` boots Vite on 5173.
  - Files: `client/package.json`, `client/vite.config.ts`, `client/tsconfig.json`, `client/index.html`
  - Requirements: 14.1

- [ ] 4.2 Configure Vite dev proxy for `/api/*` and the PWA plugin placeholder
  - Edit `client/vite.config.ts` to proxy `/api` to `http://localhost:4000` in dev (preserving cookies). Import `vite-plugin-pwa` but leave a TODO comment for full PWA config (filled in Phase 8).
  - Files: `client/vite.config.ts`
  - Requirements: 14.1, 12.1
  - Depends on: 4.1

- [ ] 4.3 Add the shared TypeScript types module
  - Create `client/src/types/api.ts` with the exact types from design.md: `Priority`, `Status`, `User`, `Subject`, `Task`, `ApiResponse<T>`. Re-export anywhere they are needed.
  - Files: `client/src/types/api.ts`
  - Requirements: 6.9

- [ ] 4.4 Build the configured axios client
  - Create `client/src/api/client.ts` with `axios.create({ baseURL: '/api', withCredentials: true, timeout: 15000 })` and the response interceptor from design.md: redirect to `/login` on 401 only when `location.pathname.startsWith('/app')`. Add a request interceptor that no-ops in dev (placeholder for future logging).
  - Files: `client/src/api/client.ts`
  - Requirements: 4.1, 14.1

- [ ] 4.5 Add the resource API modules
  - Create `client/src/api/auth.ts` (`signup`, `login`, `logout`, `me`), `client/src/api/tasks.ts` (`list`, `today`, `upcoming`, `stats`, `getById`, `create`, `update`, `remove`), `client/src/api/subjects.ts` (`list`, `create`), `client/src/api/user.ts` (`updateProfile`, `changePassword`). Each module is a thin typed wrapper over `apiClient` that returns the unwrapped `data` field of the envelope (or throws).
  - Files: `client/src/api/auth.ts`, `client/src/api/tasks.ts`, `client/src/api/subjects.ts`, `client/src/api/user.ts`
  - Requirements: 5.2, 6.1, 8.2, 16.2
  - Depends on: 4.3, 4.4

- [ ] 4.6 Build the AuthContext, AuthProvider, and useAuth hook
  - Create `client/src/auth/AuthContext.tsx` exporting the discriminated-union `AuthState` from design.md and the `AuthContextValue`. Create `client/src/auth/AuthProvider.tsx` that runs `GET /api/auth/me` on mount, exposes `signup`, `login`, `logout`, `refresh`. After login/signup, set state directly from the response (no second round-trip).
  - Files: `client/src/auth/AuthContext.tsx`, `client/src/auth/AuthProvider.tsx`
  - Requirements: 2.4, 3.3
  - Depends on: 4.5

- [ ] 4.7 Build `<ProtectedRoute>`
  - Create `client/src/auth/ProtectedRoute.tsx`: read `useAuth()`; if `loading`, render a small inline spinner (no fancy animation, just text "Loading…" is fine); if `unauthenticated`, render `<Navigate to="/login" replace />`; else render `<Outlet />`.
  - Files: `client/src/auth/ProtectedRoute.tsx`
  - Requirements: 4.1
  - Depends on: 4.6

- [ ] 4.8 Set up React Router and React Query at the app root
  - Edit `client/src/main.tsx` to wrap `<App />` with `<QueryClientProvider>`, `<BrowserRouter>`, and `<AuthProvider>`. Create `client/src/App.tsx` with a placeholder route table (just `/` -> "Hello" and `/login` -> "Login placeholder"); the real routes land in Phase 5 and 6.
  - Files: `client/src/main.tsx`, `client/src/App.tsx`
  - Requirements: 4.1
  - Depends on: 4.7

- [ ] 4.9 Set up SASS pipeline and import Bootstrap
  - Create `client/src/styles/_tokens.scss` (color, spacing, typography scale — keep it plain; B/W with one accent), `_variables.scss` (Bootstrap variable overrides), `_mixins.scss` (responsive breakpoint mixins), and `global.scss` that imports tokens, variables, Bootstrap, and mixins in that order. Import `global.scss` once from `main.tsx`.
  - Files: `client/src/styles/_tokens.scss`, `client/src/styles/_variables.scss`, `client/src/styles/_mixins.scss`, `client/src/styles/global.scss`, `client/src/main.tsx`
  - Requirements: 11.1, 11.2, 11.3, 11.5
  - Depends on: 4.8

- [ ] 4.10 Build a couple of generic shared components
  - Create `client/src/components/FormField/FormField.tsx` (label + input/textarea/select + error message wrapper, accepting react-hook-form `register` props), `client/src/components/Toast/Toast.tsx` (simple in-page toast with auto-dismiss; B/W, no fancy animations), and `client/src/components/EmptyState/EmptyState.tsx`. Each ships its own `.module.scss`.
  - Files: `client/src/components/FormField/*`, `client/src/components/Toast/*`, `client/src/components/EmptyState/*`
  - Requirements: 1.4, 5.3, 7.5, 11.4
  - Depends on: 4.9

- [ ] 4.11 Build the `useDebounce` and `useToast` hooks
  - Create `client/src/hooks/useDebounce.ts` (standard 250ms debounce hook) and `client/src/hooks/useToast.ts` (push-toast hook backed by a small context provider). Wire the `<ToastProvider>` near the app root.
  - Files: `client/src/hooks/useDebounce.ts`, `client/src/hooks/useToast.ts`, `client/src/components/Toast/ToastProvider.tsx`
  - Requirements: 7.3, 16.5
  - Depends on: 4.10

### Phase 5 — Auth Pages (Public)

- [ ] 5.1 Build the Landing page
  - Create `client/src/pages/Landing/Landing.tsx` matching the wireframe: navbar (public variant), hero with headline + subhead + Sign Up / Log In CTA buttons, a 3-card features grid, footer. Plain typography, no gradients, no illustrations. Add `Landing.module.scss`.
  - Files: `client/src/pages/Landing/Landing.tsx`, `client/src/pages/Landing/Landing.module.scss`
  - Requirements: 10.3

- [ ] 5.2 Build the public Navbar component
  - Create `client/src/components/Navbar/Navbar.tsx` with two variants: `public` (Sign Up + Log In links) and `auth` (Dashboard, My Tasks, Profile, Logout). Hamburger collapse on viewports <= 480px via Bootstrap's responsive nav. Plain B/W styling.
  - Files: `client/src/components/Navbar/Navbar.tsx`, `client/src/components/Navbar/Navbar.module.scss`
  - Requirements: 10.1, 10.2

- [ ] 5.3 Build the Signup page
  - Create `client/src/pages/Signup/Signup.tsx` using `useForm<SignupInput>` with `zodResolver(signupSchema)`. Render four `<FormField>`s (name, email, password, confirmPassword). On submit, call `auth.signup`, then `navigate('/app/dashboard')`. Surface 409 ("Email is already in use") and 400 field errors inline. Include the link to `/login`.
  - Files: `client/src/pages/Signup/Signup.tsx`, `client/src/pages/Signup/Signup.module.scss`
  - Requirements: 1.1, 1.4, 1.5, 1.6
  - Depends on: 4.6, 4.10, 2.6

- [ ] 5.4 Build the Login page
  - Create `client/src/pages/Login/Login.tsx` using `useForm<LoginInput>` with `zodResolver(loginSchema)`. On submit, call `auth.login`, then `navigate('/app/dashboard')`. Surface 401 ("Incorrect email or password") inline above the form (do not point at a specific field, per Req 2.3). Include link to `/signup`.
  - Files: `client/src/pages/Login/Login.tsx`, `client/src/pages/Login/Login.module.scss`
  - Requirements: 2.1, 2.3
  - Depends on: 5.3

- [ ] 5.5 Wire the public routes into the route table
  - Edit `client/src/App.tsx` to register `/`, `/signup`, `/login`, and a `*` `<NotFound />` placeholder. Both `/signup` and `/login` should redirect to `/app/dashboard` if `useAuth().status === 'authenticated'`.
  - Files: `client/src/App.tsx`, `client/src/pages/NotFound/NotFound.tsx`
  - Requirements: 1.6, 2.4
  - Depends on: 5.4

### Phase 6 — Authenticated App Pages

- [ ] 6.1 Wire the protected route shell
  - Edit `client/src/App.tsx` to add `<Route path="/app" element={<ProtectedRoute />}>` with nested children for `dashboard`, `tasks`, `tasks/new`, `tasks/:id/edit`, `profile`. Each renders a placeholder for now; pages land in subsequent tasks.
  - Files: `client/src/App.tsx`
  - Requirements: 4.1
  - Depends on: 5.5

- [ ] 6.2 Build the React Query hooks for tasks and subjects
  - Create `client/src/hooks/useTasks.ts` exporting `useTasksList(query)`, `useTaskById(id)`, `useTodayTasks()`, `useUpcomingTasks()`, `useTaskStats()`, plus mutations `useCreateTask`, `useUpdateTask`, `useDeleteTask` that all `invalidateQueries(['tasks'])`. Create `client/src/hooks/useSubjects.ts` with `useSubjectsList()` and `useCreateSubject()`.
  - Files: `client/src/hooks/useTasks.ts`, `client/src/hooks/useSubjects.ts`
  - Requirements: 6.6, 9.6
  - Depends on: 4.5

- [ ] 6.3 Build the Dashboard page
  - Create `client/src/pages/Dashboard/Dashboard.tsx` rendering the auth Navbar, a `<WelcomeBar />` ("Welcome back, {firstName}. You have {n} tasks due today."), `<StatCardsRow />` (4 cards: Total / Due Today / Completed / Subjects), `<DueTodayPanel />` (table from `useTodayTasks`), `<WeeklyProgressPanel />` (per-subject Bootstrap progress bars from `stats.weeklyProgress`), `<UpcomingPanel />` (from `useUpcomingTasks`). Plain styling, no charts, no gradients.
  - Files: `client/src/pages/Dashboard/Dashboard.tsx`, `client/src/pages/Dashboard/Dashboard.module.scss`, plus colocated panel components
  - Requirements: 9.1, 9.2, 9.3, 9.4, 9.5, 9.6
  - Depends on: 6.2

- [ ] 6.4 Build the MyTasks page — base layout, table, toggle, delete
  - Create `client/src/pages/MyTasks/MyTasks.tsx` rendering the page header with an "Add Task" button, a `<TaskTable />` with columns matching the wireframe (checkbox, title, subject, due date, priority, actions), per-row Edit and Delete buttons. Hook the checkbox to a `useUpdateTask` mutation that flips status. Show a confirmation dialog for Delete.
  - Files: `client/src/pages/MyTasks/MyTasks.tsx`, `client/src/pages/MyTasks/MyTasks.module.scss`, `client/src/components/ConfirmDialog/*`
  - Requirements: 6.1, 6.4, 6.5, 6.6
  - Depends on: 6.2

- [ ] 6.5 Add filters, search, and sort to MyTasks
  - Extend MyTasks with a `<FilterBar />`: `<SubjectTabs />` (All + one tab per subject from `useSubjectsList`), a `<SearchInput />` debounced 250ms via `useDebounce`, and a `<SortSelect />` (Due Date asc, Priority H→L, Subject A→Z, Status). Each control updates a local query state object that drives the `useTasksList(query)` call. Render the empty state when no tasks match.
  - Files: `client/src/pages/MyTasks/MyTasks.tsx` (extended), `client/src/pages/MyTasks/FilterBar.tsx`
  - Requirements: 7.1, 7.2, 7.3, 7.4, 7.5
  - Depends on: 6.4

- [ ] 6.6 Add pagination to MyTasks
  - Build `client/src/components/Pagination/Pagination.tsx` rendering Prev/Next buttons (disabled at boundaries) and a "Showing X of Y" footer text. Wire it into MyTasks: page-size 6 fixed, current page in local state, `setPage(1)` whenever any filter/search/sort changes.
  - Files: `client/src/components/Pagination/Pagination.tsx`, `client/src/components/Pagination/Pagination.module.scss`, `client/src/pages/MyTasks/MyTasks.tsx`
  - Requirements: 6.8, 6.9, 6.10
  - Depends on: 6.5

- [ ] 6.7 Build the shared `<TaskForm />` component
  - Create `client/src/components/TaskForm/TaskForm.tsx` accepting `mode: 'create' | 'edit'` and `initialValues?: Task`. Fields: title, subject (with the inline "+ New subject" option that calls `useCreateSubject`; if 409, transparently use the returned existing subject id per Req 8.3), dueDate, priority, status, notes. `react-hook-form + zodResolver(taskCreateSchema)`. Emits `onSubmit(values)` to the parent.
  - Files: `client/src/components/TaskForm/TaskForm.tsx`, `client/src/components/TaskForm/TaskForm.module.scss`
  - Requirements: 5.1, 5.3, 5.4, 8.1, 8.3
  - Depends on: 6.2, 4.10

- [ ] 6.8 Build the AddTask page
  - Create `client/src/pages/AddTask/AddTask.tsx` rendering `<PageHeader title="Add Task" />` and `<TaskForm mode="create" onSubmit={create} />`. On success, `navigate('/app/tasks')`. On Cancel, navigate back without submitting. Handle 400 server errors by mapping `error.fields` onto the form via `setError`.
  - Files: `client/src/pages/AddTask/AddTask.tsx`, `client/src/pages/AddTask/AddTask.module.scss`
  - Requirements: 5.1, 5.2, 5.4, 5.5, 5.6, 5.7
  - Depends on: 6.7

- [ ] 6.9 Build the EditTask page (full page, not modal)
  - Create `client/src/pages/EditTask/EditTask.tsx` reading `:id` from the route, fetching via `useTaskById`, rendering `<TaskForm mode="edit" initialValues={task} onSubmit={update} />`. On 404 (task not owned/missing), render the "Task not found" empty state with a link back to `/app/tasks`. On success, navigate back to `/app/tasks`.
  - Files: `client/src/pages/EditTask/EditTask.tsx`, `client/src/pages/EditTask/EditTask.module.scss`
  - Requirements: 6.2, 6.3, 6.7
  - Depends on: 6.7

- [ ] 6.10 Build the Profile page — Account Information card
  - Create `client/src/pages/Profile/Profile.tsx` with a single-column 640px max-width layout. First card: "Account Information" with editable `name` and `email` fields pre-filled from `useAuth().user`, plus a conditionally-rendered `currentPassword` field that appears only when `email` is dirty. Save button disabled until at least one field has changed. On submit, call `user.updateProfile`, then `auth.refresh()` so the navbar name updates. Show a success toast.
  - Files: `client/src/pages/Profile/Profile.tsx`, `client/src/pages/Profile/Profile.module.scss`
  - Requirements: 16.1, 16.2, 16.3, 16.4, 16.5
  - Depends on: 4.6, 4.10

- [ ] 6.11 Add the Change Password card to the Profile page
  - Extend `Profile.tsx` with the second card containing three password fields and an "Update Password" button. On submit, call `user.changePassword`, show a success toast, clear all three fields. Surface 401 ("Current password is incorrect") inline next to the current-password field. Session must remain valid (do not force re-login).
  - Files: `client/src/pages/Profile/Profile.tsx` (extended)
  - Requirements: 16.6, 16.7, 16.8, 16.9, 16.10
  - Depends on: 6.10

- [ ] 6.12 Wire all the pages into the protected route table
  - Replace the placeholder children added in 6.1 with the real page components. Verify each route renders correctly when navigating directly (deep linking).
  - Files: `client/src/App.tsx`
  - Requirements: 4.1
  - Depends on: 6.3, 6.6, 6.8, 6.9, 6.11

- [ ] 6.13 Frontend checkpoint — exercise every page in the browser
  - Run `npm run dev` (both client and server). In a fresh incognito window: visit `/`, sign up, land on `/app/dashboard`, navigate to My Tasks, add a task with a brand-new subject, edit it, toggle complete, delete with confirmation, change page on a longer list, open Profile, change name, change password, log out, log in with the new password. Note any UX or wiring bugs and fix before moving on.
  - Files: (verification only)
  - Requirements: 1.1, 1.6, 5.2, 6.1, 6.4, 6.5, 6.8, 9.1, 16.1, 16.7
  - Depends on: 6.12

### Phase 7 — Styling Polish and Responsive Breakpoints

- [ ] 7.1 Lock the design tokens to the school-project aesthetic
  - Refine `_tokens.scss`: greyscale palette plus a single dark accent (e.g., `#111` for primary, `#666` for secondary text, `#eee` for borders, white background). Spacing scale in 4px increments (4, 8, 12, 16, 24, 32). System font stack only — no Google Fonts. No gradients, no shadows beyond a single subtle 1px border. Update `_variables.scss` Bootstrap overrides to match.
  - Files: `client/src/styles/_tokens.scss`, `client/src/styles/_variables.scss`
  - Requirements: 11.2, 11.3

- [ ] 7.2 Audit each page module SCSS for cohesion
  - Walk each page's `.module.scss` and replace any hardcoded color/spacing values with `@use` references to the tokens. Remove any decorative styles (animations, gradients, fancy shadows) that crept in. Keep selectors flat — no nesting beyond two levels.
  - Files: every `client/src/pages/**/*.module.scss` and `client/src/components/**/*.module.scss`
  - Requirements: 11.1, 11.4

- [ ] 7.3 Implement the responsive breakpoint behavior
  - Add the breakpoint mixins (`mobile`, `tablet`, `desktop`) to `_mixins.scss`. Apply them: navbar collapses to hamburger at <= 480px; dashboard's two-column layout stacks on mobile; stat cards row goes 1x4 on desktop, 2x2 on tablet, 1x4 stacked on mobile; ensure no page horizontally scrolls at 375 / 768 / 1280 px.
  - Files: `client/src/styles/_mixins.scss`, plus the relevant page `.module.scss` files
  - Requirements: 10.1, 10.2, 10.3, 10.4

- [ ] 7.4 Enforce the 44px minimum tap target
  - Add a base style in `global.scss` ensuring all `<button>` and form inputs are at least 44px tall. Audit the wireframe-based pages to confirm no button slips below.
  - Files: `client/src/styles/global.scss`
  - Requirements: 10.5

- [ ] 7.5 Manual responsive QA at three breakpoints
  - Use Chrome DevTools device emulation at 375px (iPhone SE), 768px (iPad), 1280px (desktop). Walk every page in both authenticated and unauthenticated states. Capture any horizontal scroll, overlapping text, or unreadable contrast and fix.
  - Files: (verification + small follow-up edits)
  - Requirements: 10.4
  - Depends on: 7.3, 7.4

### Phase 8 — PWA Wiring

- [ ] 8.1 Add manifest assets
  - Place a 192x192 and a 512x512 PNG icon under `client/public/`. Keep them simple — a black square with the letters "SP" in white is fine for a school project. Also create `client/public/offline.html` as a static page with the SP mark, an "You are offline" message, and a Retry button. No emojis.
  - Files: `client/public/icon-192.png`, `client/public/icon-512.png`, `client/public/offline.html`
  - Requirements: 12.1, 12.3

- [ ] 8.2 Configure `vite-plugin-pwa` fully
  - In `client/vite.config.ts`, replace the placeholder VitePWA call with the full config from design.md: `registerType: 'autoUpdate'`, the manifest fields (name, short_name, start_url, display, background_color `#ffffff`, theme_color `#111111` to match the B/W aesthetic, both icons including a maskable variant), and the `workbox` config with `navigateFallback: '/offline.html'` and `navigateFallbackDenylist: [/^\/api\//]`.
  - Files: `client/vite.config.ts`
  - Requirements: 12.1, 12.2, 12.5
  - Depends on: 8.1

- [ ] 8.3 Verify PWA behavior in production preview
  - Run `npm run build` then `npm run preview` in the client. In Chrome DevTools Application tab, confirm: manifest is detected with the correct fields, service worker is registered, the install prompt is available. Toggle "Offline" in the Network tab and reload — the offline.html should render. Visit `/api/auth/me` while offline — should fail at the network layer, NOT serve a cached response.
  - Files: (verification only)
  - Requirements: 12.3, 12.4, 12.5
  - Depends on: 8.2

- [ ] 8.4 Run a Lighthouse PWA audit
  - In Chrome DevTools, run Lighthouse against the local production preview, PWA category. Confirm score >= 90. Fix any flagged issues (most commonly: missing maskable icon, missing theme color meta tag, viewport meta tag).
  - Files: (verification + small follow-up edits to `client/index.html` if needed)
  - Requirements: 12.4
  - Depends on: 8.3

### Phase 9 — Production Build Wiring (Single Origin)

- [ ] 9.1 Make Express serve the built React bundle in production
  - In `server/src/app.ts`, after the API routes but before the `notFound` handler, mount `express.static(path.join(__dirname, '../../client/dist'))` and add a catch-all `app.get('*', ...)` that returns `client/dist/index.html` for any non-API GET. Guard both behind `if (env.NODE_ENV === 'production')`. Set `Cache-Control: public, max-age=31536000, immutable` for `assets/*` and `no-cache` for `index.html`.
  - Files: `server/src/app.ts`
  - Requirements: 14.1, 13.4
  - Depends on: 6.13

- [ ] 9.2 Add the production build script at the root
  - Verify the root `package.json` `build` script runs `npm --workspace client run build` first, then `npm --workspace server run build`. Confirm `npm start` runs `node server/dist/index.js` and that running it locally with `NODE_ENV=production` serves both the SPA and the API on the same port.
  - Files: `package.json`, `server/package.json`
  - Requirements: 14.1, 14.4
  - Depends on: 9.1

- [ ] 9.3 Local production smoke test
  - Build, then start the production server locally with a real `MONGODB_URI` and `SESSION_SECRET`. Open `http://localhost:4000` in a browser. Sign up, add a task, log out, log in. Confirm: no CORS errors in the console, the session cookie is set on the same origin, the SPA loads from `/`, and `/api/*` works.
  - Files: (verification only)
  - Requirements: 14.1, 14.5
  - Depends on: 9.2

### Phase 10 — Render and Atlas Deployment

- [ ] 10.1 Provision the MongoDB Atlas M0 cluster
  - Create an Atlas project (free tier), spin up an M0 cluster, create one database user with read/write to one database (`study_partner`), set the network access list to `0.0.0.0/0` (Render does not provide static egress IPs on the free tier). Capture the connection string for use as `MONGODB_URI`.
  - Files: (external setup; capture the URI in your local `.env` and into Render later)
  - Requirements: 14.3

- [ ] 10.2 Write `render.yaml` blueprint
  - Create `render.yaml` at the repo root declaring a single web service: name `studypartner`, env `node`, plan `free`, `buildCommand: npm install && npm run build`, `startCommand: npm start`, `envVars` listing `NODE_ENV=production`, `SESSION_SECRET` (sync: false, so it must be set in dashboard), `MONGODB_URI` (sync: false). Document in the README that secrets are configured in the Render dashboard.
  - Files: `render.yaml`
  - Requirements: 14.2, 14.4

- [ ] 10.3 Push the repo to GitHub
  - Create a public GitHub repo named exactly `project3-study-partner` under the student's personal account. Add it as `origin` to the local repo, push `main` with `-u`. Verify the repo is reachable in a browser.
  - Files: (git remote)
  - Requirements: 15.1, 15.2
  - Depends on: 0.5

- [ ] 10.4 Connect Render to the GitHub repo and deploy
  - In the Render dashboard, create a new Web Service from the GitHub repo. Render should detect `render.yaml`. Set the three env vars (`NODE_ENV`, `SESSION_SECRET` — generate a fresh 32-byte hex string, `MONGODB_URI` — from 10.1) in the dashboard. Trigger the first deploy. Watch the build log; fix any failures.
  - Files: (external setup)
  - Requirements: 14.2, 14.4, 14.5
  - Depends on: 10.2, 10.3

- [ ] 10.5 Live smoke test against the Render URL
  - Open the Render-provided HTTPS URL. Sign up with a brand-new email, add a task, mark it complete, log out, log back in, edit the task, delete it. Confirm the session cookie has `Secure; HttpOnly; SameSite=Lax` in the browser devtools. Confirm the URL redirects from `http://` to `https://` automatically. If anything fails, check the Render logs and fix.
  - Files: (verification only)
  - Requirements: 13.1, 13.2, 13.3, 14.5
  - Depends on: 10.4

- [ ] 10.6 Capture deployment screenshots for the README and submission
  - Take screenshots of the live app: landing, signup, login, dashboard, my tasks (with several tasks visible), add task, profile. Save them under `docs/screenshots/`. These will be embedded in the README and used in the GAP submission.
  - Files: `docs/screenshots/*.png`
  - Requirements: 15.3
  - Depends on: 10.5

### Phase 11 — README and GAP Submission

- [ ] 11.1 Write the comprehensive README
  - Replace the placeholder `README.md` with sections: project description, screenshots (referencing 10.6), tech stack, repo structure, local dev setup (clone, `npm install`, fill `.env` from `.env.example`, `npm run dev`), production deploy steps (Atlas + Render walkthrough), and a rubric checklist table mapping each rubric item to the file path or commit that satisfies it. Plain prose; no badges, no decorative banners, no emojis.
  - Files: `README.md`
  - Requirements: 15.3
  - Depends on: 10.6

- [ ] 11.2 Final cross-check against the rubric
  - Walk every row of the rubric traceability table in `requirements.md`. For each item, click through the live app (or open the relevant file) and confirm the requirement is demonstrably met. If something is missing, file a follow-up task and fix before submission.
  - Files: (verification only)
  - Requirements: 1.1, 2.1, 5.1, 6.1, 9.1, 10.1, 11.1, 12.1, 13.1, 14.1, 15.1, 16.1
  - Depends on: 11.1

- [ ] 11.3 Final commit and push
  - Stage all final changes (README, screenshots, render.yaml, any last fixes from 11.2), commit with a message like `docs: complete README and rubric mapping`, and push to GitHub. Confirm the GitHub repo is in sync with what is deployed on Render.
  - Files: (git operation)
  - Requirements: 15.1, 15.2
  - Depends on: 11.2

- [ ] 11.4 Submit to GAP
  - Paste the GitHub repo URL and the live Render URL into the Module 6 dropbox in GAP. Save the submission.
  - Files: (external)
  - Requirements: 15.5
  - Depends on: 11.3

## Notes

- Tasks are sequential within a phase. Do not start phase N+1 until phase N's checkpoint passes.
- Every task lists its requirement IDs so progress can be ticked off against the rubric in real time.
- Tests are not called out as separate tasks because the rubric does not grade test coverage; if you want to add Vitest unit tests or a Playwright smoke spec for your own confidence, slot them in alongside the controllers (server) and pages (client) — design.md describes the recommended setup.
- Anything labeled "verification only" is a manual checkpoint, not a code change. Do it before moving on.
- The aesthetic stays plain throughout: B/W, system fonts, basic Bootstrap components, no fancy animations or gradients, no emojis as icons. This is a school capstone, not a polished commercial product.

## Coverage

Every requirement in `requirements.md` (1.x through 16.x) is referenced by at least one task above:

- Req 1 (Signup): 2.6, 2.8, 2.12, 2.13, 5.3, 5.5, 6.13, 11.2
- Req 2 (Login + Sessions): 2.2, 2.6, 2.7, 2.9, 2.11, 2.12, 2.13, 5.4, 5.5, 6.13, 11.2
- Req 3 (Logout): 2.10, 2.12, 2.13, 5.5
- Req 4 (Authorization): 2.3, 2.4, 3.8, 4.7, 6.1, 9.1
- Req 5 (Add Task): 3.2, 3.3, 3.6, 6.7, 6.8, 6.13, 11.2
- Req 6 (View/Edit/Delete + Pagination): 3.2, 3.7, 3.8, 6.2, 6.4, 6.5, 6.6, 6.9, 9.1, 11.2
- Req 7 (Filter/Search/Sort): 3.7, 6.5, 4.10, 4.11
- Req 8 (Subjects): 3.1, 3.3, 3.5, 6.7
- Req 9 (Dashboard): 3.2, 3.9, 6.2, 6.3, 11.2
- Req 10 (Responsive): 5.1, 5.2, 7.3, 7.4, 7.5, 11.2
- Req 11 (SASS + Bootstrap): 4.9, 7.1, 7.2, 11.2
- Req 12 (PWA): 4.2, 8.1, 8.2, 8.3, 8.4, 11.2
- Req 13 (SSL): 1.4, 2.2, 9.1, 10.5, 11.2
- Req 14 (Deployment): 0.3, 1.1, 1.2, 1.5, 4.4, 9.1, 9.2, 9.3, 10.1, 10.2, 10.4, 10.5, 11.2
- Req 15 (Source Control + Submission): 0.1, 0.2, 0.3, 0.4, 0.5, 10.3, 10.6, 11.1, 11.3, 11.4
- Req 16 (Profile): 3.4, 3.10, 3.11, 3.12, 6.10, 6.11, 6.13, 11.2

Coverage: every requirement has at least one task — verified.
