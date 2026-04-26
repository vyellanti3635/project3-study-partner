# Requirements Document: StudyPartner

## Introduction

StudyPartner is a single-page web application that helps college and online students manage their academic tasks across multiple subjects from one place. It is the Westcliff University capstone project (Project 3) and must satisfy a fixed course rubric: it is built as a React + Express + MongoDB SPA, secured with session-based authentication and SSL, styled with SASS, installable as a PWA, and deployed to a live server with the source code published to GitHub.

The product vision (per the proposal deck and wireframes) is a focused, mobile-friendly task manager: students sign up, log in, add assignments tagged by subject and priority, and use a dashboard to see what is due today, what is upcoming, and how they are progressing each week. There are no group features, no shared boards, and no third-party integrations in scope for v1 — every task belongs to exactly one user.

## Glossary

- **SPA**: Single-Page Application. A React app where navigation happens client-side (React Router) without full page reloads.
- **Session**: A server-side record of a logged-in user, identified by a session ID stored in an httpOnly cookie on the client and persisted in MongoDB via `connect-mongo`.
- **Cookie (session cookie)**: An httpOnly, Secure cookie holding the session ID. The browser sends it automatically on every request to the same origin; JavaScript cannot read it.
- **Authentication**: Verifying *who* a user is (login with email + password).
- **Authorization**: Verifying *what* a user is allowed to do (e.g., only the owner of a task can edit or delete it).
- **PWA**: Progressive Web App. A web app with a manifest and service worker that can be installed to the home screen and opens an app-shell view when offline.
- **Service Worker**: Background script registered by the browser that caches the app shell and intercepts network requests for offline support.
- **App Shell**: The minimum HTML, CSS, and JS needed to render the UI frame (navbar, layout, login screen) without network access.
- **Task**: A single to-do item owned by one user. Has title, subject, due date, priority, status, and optional notes.
- **Subject**: A course/topic label used to group and filter tasks (e.g., "Math 101", "CS 310"). Stored as a separate per-user collection so the same subject can be reused across tasks and renamed in one place.
- **Priority**: One of `Low`, `Medium`, `High`. Used for sorting and visual emphasis.
- **Status**: One of `Not Started`, `In Progress`, `Completed`. The task list checkbox toggles between `Completed` and the previous non-completed value.
- **Due Today**: Tasks whose due date falls on the user's local current calendar date and whose status is not `Completed`.
- **Protected Route**: A client-side route that redirects unauthenticated visitors to `/login`, and a server-side endpoint that returns `401` to unauthenticated requests.
- **Rubric**: The fixed list of graded requirements provided by the Westcliff course. Every rubric item must be demonstrably met in the deliverable.
- **Same-Origin Production**: The deployment topology where the Express server serves the built React bundle on the same host and port, so the browser sends the session cookie automatically and there is no CORS configuration in production.
- **Render**: The hosting provider used for the live server (Express + static React bundle). Provides a free TLS certificate.
- **Atlas**: MongoDB Atlas — the managed MongoDB cloud database (free M0 tier).

## Requirements

### Requirement 1: Account Creation (Sign Up)

**User Story:** As a new student, I want to create a StudyPartner account with my name, email, and a password, so that I have a private space for my tasks.

#### Acceptance Criteria

1. WHEN the user navigates to `/signup`, THE SignupPage SHALL render a form with fields for full name, email, password, and password confirmation, with the email and password marked as required.
2. WHEN the user submits the signup form with all fields valid, THE AuthAPI SHALL create a new user record, hash the password with bcrypt (cost factor >= 10), establish a session, and respond with the new user's id and name.
3. IF the submitted email is already registered, THEN THE AuthAPI SHALL respond with HTTP 409 and a message of "Email is already in use" without creating a duplicate user.
4. IF the submitted password is shorter than 8 characters, OR the password and confirmation do not match, OR the email is not a valid email format, THEN THE SignupPage SHALL display an inline error next to the offending field and SHALL NOT submit the request.
5. WHEN the AuthAPI receives a signup request, THE AuthAPI SHALL re-validate every field server-side and SHALL reject the request with HTTP 400 and field-level error messages if any field fails validation, even if the client allowed it through.
6. WHEN account creation succeeds, THE SignupPage SHALL redirect the browser to `/dashboard`.
7. THE AuthAPI SHALL NOT store, log, or return the plaintext password at any point.

### Requirement 2: Login with Session Authentication

**User Story:** As a returning student, I want to log in with my email and password and stay logged in across page reloads, so that I do not have to sign in every time I open the app.

#### Acceptance Criteria

1. WHEN the user navigates to `/login`, THE LoginPage SHALL render a form with email and password fields and a submit button.
2. WHEN the user submits valid credentials, THE AuthAPI SHALL verify the password against the bcrypt hash, create a server-side session in the MongoDB session store via `connect-mongo`, and set an httpOnly cookie containing the session ID.
3. IF the credentials are invalid (unknown email or wrong password), THEN THE AuthAPI SHALL respond with HTTP 401 and a generic message of "Incorrect email or password" without revealing which field was wrong, and THE LoginPage SHALL display that message inline.
4. WHEN the user has an active session and reloads the page or opens a new tab on the same origin, THE AuthContext SHALL detect the session via `GET /api/auth/me` and SHALL keep the user logged in without re-prompting for credentials.
5. THE session cookie SHALL be `httpOnly`, SHALL be `Secure` in production, SHALL use `SameSite=Lax`, and SHALL have a maximum age of 7 days with rolling renewal on each authenticated request.
6. THE session SHALL be stored server-side in MongoDB (via `connect-mongo`) and SHALL NOT contain the user's password or any other sensitive credential beyond the user id.
7. THE login form SHALL be rate-limited so that more than 10 failed attempts from the same IP within 15 minutes return HTTP 429.

### Requirement 3: Logout

**User Story:** As a logged-in student, I want to log out, so that no one else using my device can see or change my tasks.

#### Acceptance Criteria

1. WHEN the user clicks the "Logout" button in the authenticated navbar, THE AuthContext SHALL call `POST /api/auth/logout`.
2. WHEN the AuthAPI receives a logout request, THE AuthAPI SHALL destroy the server-side session record and SHALL clear the session cookie on the response.
3. WHEN logout completes, THE client SHALL redirect to `/login` and SHALL discard any in-memory user state.
4. WHEN a logged-out user attempts to access any protected route, THE client router SHALL redirect to `/login`, AND THE server SHALL respond `401 Unauthorized` to any protected API call.

### Requirement 4: Authorization and Protected Routes

**User Story:** As a student, I want my tasks to be visible only to me, so that my academic data stays private.

#### Acceptance Criteria

1. WHEN any client-side route under `/app/*` (Dashboard, My Tasks, Add Task, Edit Task, Profile) is visited without an active session, THE client router SHALL redirect to `/login`.
2. WHEN any API endpoint under `/api/tasks` or `/api/subjects` receives a request without a valid session, THE server SHALL respond with HTTP 401 and SHALL NOT execute the requested operation.
3. IF a logged-in user requests a task or subject whose `userId` does not match their own session user id, THEN THE server SHALL respond with HTTP 404 (not 403, to avoid leaking the existence of other users' resources).
4. THE server SHALL NEVER return another user's tasks or subjects in any list or detail response, regardless of query parameters.
5. WHEN a user is deleted (future feature, out of scope for v1), THE design SHALL allow cascading deletion of their tasks and subjects via the `userId` foreign key (this requirement documents the data model constraint, not a v1 feature).

### Requirement 5: Add Task with Form Validation

**User Story:** As a student, I want to add a new task with a title, subject, due date, and priority, so that it shows up on my dashboard and task list.

#### Acceptance Criteria

1. WHEN the user navigates to `/app/tasks/new`, THE AddTaskPage SHALL render a form with fields for title (text, required), subject (select from the user's subjects, required), due date (date picker, required), priority (select Low/Medium/High, required), notes (textarea, optional, max 1000 characters), and status (select Not Started / In Progress / Completed, defaults to Not Started).
2. WHEN the user submits the form with all required fields valid, THE TaskAPI SHALL create a new task scoped to the current session user and respond with the created task including its server-generated `_id` and `createdAt`.
3. IF the title is empty, the subject is unselected, the due date is missing or unparseable, or the priority is unselected, THEN THE AddTaskPage SHALL display inline error messages next to each offending field and SHALL NOT submit the request.
4. WHEN the TaskAPI receives a create request, THE TaskAPI SHALL re-validate every field server-side using a schema validator and SHALL reject the request with HTTP 400 and a structured list of field errors if any field fails.
5. IF the submitted subject id does not belong to the current user, THEN THE TaskAPI SHALL respond with HTTP 400 and a "Invalid subject" error.
6. WHEN task creation succeeds, THE AddTaskPage SHALL redirect to `/app/tasks` and the new task SHALL appear at the top of the user's task list.
7. WHEN the user clicks "Cancel" on the AddTaskPage, THE client SHALL navigate back to `/app/tasks` without sending a request.

### Requirement 6: View, Edit, and Delete Tasks

**User Story:** As a student, I want to update or delete my tasks, so that I can keep my list accurate as my plans change.

#### Acceptance Criteria

1. WHEN the user navigates to `/app/tasks`, THE MyTasksPage SHALL render a table of the current user's tasks with columns for completion checkbox, title, subject, due date, priority, and action buttons (Edit, Delete).
2. WHEN the user clicks "Edit" on a task row, THE client SHALL navigate to `/app/tasks/:id/edit` and THE EditTaskPage SHALL render the same form as Add Task with all fields pre-populated from the task's current values.
3. WHEN the user submits the edit form, THE TaskAPI SHALL update only the fields that were changed (PATCH semantics) and SHALL return the updated task. Inline validation rules from Requirement 5 SHALL apply identically.
4. WHEN the user clicks "Delete" on a task row, THE client SHALL show a confirmation dialog, AND IF the user confirms, THE TaskAPI SHALL delete the task and the row SHALL be removed from the visible list without a full page reload.
5. WHEN the user clicks the completion checkbox on a task row, THE client SHALL toggle the task's status between `Completed` and `Not Started` (or its previous non-completed value) via `PATCH /api/tasks/:id`, AND completed tasks SHALL render with a strikethrough style.
6. WHEN any task list updates (create, edit, delete, toggle), THE view SHALL re-render to reflect the change without requiring the user to manually reload the page (rubric item: "update and add information on the view").
7. IF the user attempts to edit or delete a task whose id does not exist or does not belong to them, THEN THE server SHALL respond with HTTP 404 and THE client SHALL display a "Task not found" message.
8. THE MyTasksPage SHALL paginate the task list with a fixed page size of 6 tasks per page (matching the wireframe "Showing 6 of 12" indicator), SHALL render Prev/Next buttons that are disabled at the first and last pages respectively, AND SHALL render a footer text of the form "Showing X of Y" reflecting the current page slice and total count.
9. WHEN the user clicks Prev or Next, THE client SHALL request `GET /api/tasks?page=N&limit=6` (combined with any active filter, search, and sort query parameters) and THE TaskAPI SHALL return a paginated envelope `{ success, data: Task[], error: null, meta: { total, page, limit } }` per the project's API response convention.
10. WHEN any filter, search, or sort changes, THE MyTasksPage SHALL reset the current page to 1 before re-fetching, so that the user is not stranded on a now-empty page.

### Requirement 7: Filter and Search Tasks

**User Story:** As a student with tasks across multiple courses, I want to filter my task list by subject and search by title, so that I can focus on what I need right now.

#### Acceptance Criteria

1. WHEN the user navigates to `/app/tasks`, THE MyTasksPage SHALL render filter tabs labeled "All" plus one tab per subject the user owns.
2. WHEN the user clicks a subject filter tab, THE MyTasksPage SHALL show only tasks whose `subjectId` matches the selected subject (or all tasks when "All" is active).
3. WHEN the user types in the search input, THE MyTasksPage SHALL debounce by 250ms and filter the visible task list to those whose title contains the search string (case-insensitive).
4. WHEN the user changes the sort selector, THE MyTasksPage SHALL sort the visible tasks by the selected field (Due Date ascending, Priority High→Low, Subject A→Z, or Status Not-Started → In-Progress → Completed).
5. WHEN no tasks match the active filter and search, THE MyTasksPage SHALL render an empty state with a "No tasks match" message and an "Add Task" CTA.

### Requirement 8: Subject Management

**User Story:** As a student, I want to organize my tasks by subject, so that I can group related work together.

#### Acceptance Criteria

1. WHEN the user creates their first task, THE app SHALL allow the user to add a subject inline from the Add Task form (e.g., a "+ New subject" option in the subject select that opens a small inline input).
2. WHEN the user adds a new subject, THE SubjectAPI SHALL create a subject record scoped to the current user with a name (1-50 chars, required) and respond with its `_id`.
3. IF the user attempts to create a subject with a name that already exists for that user (case-insensitive), THEN THE SubjectAPI SHALL respond with HTTP 409 and the existing subject's id, AND the client SHALL silently use the existing subject instead of creating a duplicate.
4. WHEN a subject is referenced by one or more tasks, the subject SHALL NOT be deletable in v1 (out of scope; documented for future work).
5. THE SubjectAPI SHALL only return subjects belonging to the current session user.

### Requirement 9: Dashboard Overview

**User Story:** As a student opening StudyPartner, I want a dashboard that summarizes my workload at a glance, so that I know what to do today and how I am tracking this week.

#### Acceptance Criteria

1. WHEN the user navigates to `/app/dashboard`, THE DashboardPage SHALL render a welcome bar containing the user's first name and a count of tasks due today.
2. THE DashboardPage SHALL render four stat cards labeled "Total Tasks", "Due Today", "Completed", and "Subjects" with live counts derived from the user's data.
3. THE DashboardPage SHALL render a "Due Today" table listing all tasks whose due date matches the user's current local calendar date AND whose status is not `Completed`, with columns for title, subject, due date, and priority.
4. THE DashboardPage SHALL render a "Progress This Week" panel showing one progress bar per subject, where the percentage is `(completed tasks for that subject in the current ISO week) / (total tasks for that subject in the current ISO week) * 100`. Subjects with zero tasks this week SHALL be omitted.
5. THE DashboardPage SHALL render an "Upcoming" panel listing the next five tasks (ordered by due date ascending) whose due date is after today and whose status is not `Completed`.
6. WHEN any task is created, edited, deleted, or toggled, THE DashboardPage SHALL reflect the change on the next visit without requiring a manual page reload (rubric item: "update and add information on the view"). It is acceptable to refetch on navigation; live websocket updates are out of scope.

### Requirement 10: Responsive Layout (Multi-Device)

**User Story:** As a student who uses both my phone and my laptop, I want StudyPartner to work on any screen size, so that I can check tasks on the go and edit them later at my desk.

#### Acceptance Criteria

1. WHEN the app is viewed on a mobile viewport (width <= 480px), THE navbar SHALL collapse into a hamburger menu and the dashboard's two-column layout SHALL stack into a single column.
2. WHEN the app is viewed on a tablet viewport (481-1024px), THE layouts SHALL fluidly adapt using CSS grid and Bootstrap's responsive grid; the dashboard's stat-card row SHALL render as 2x2 instead of 1x4.
3. WHEN the app is viewed on a desktop viewport (>= 1025px), THE layouts SHALL match the wireframes in `docs/wireframes/`.
4. THE app SHALL pass Chrome DevTools device emulation visual checks at three breakpoints (375px iPhone, 768px iPad, 1280px desktop) without horizontal scrolling on any page.
5. ALL form inputs and buttons SHALL be at least 44px tall on touch devices (per WCAG 2.5.5 / Apple HIG minimum tap target guidance).

### Requirement 11: Styling with SASS and Bootstrap

**User Story:** As the developer, I want the app's styles organized in SASS modules and built on Bootstrap 5, so that the UI is consistent, maintainable, and meets the rubric's "SASS or LESS" requirement.

#### Acceptance Criteria

1. THE client SHALL use SASS (`.scss`) for all custom styles; vanilla CSS files SHALL only exist for vendor imports or generated output.
2. THE client SHALL import Bootstrap 5 via SASS (`@import "bootstrap/scss/bootstrap"` or selective module imports) so that Bootstrap variables can be overridden in a single `_variables.scss` file.
3. THE client SHALL define a single design tokens file (`_tokens.scss`) containing the color palette, spacing scale, and typography scale used in the wireframes.
4. EACH React page or feature module SHALL have its own scoped SASS module (`PageName.module.scss`) co-located with the component to avoid global selector collisions.
5. THE production build SHALL emit a single minified CSS bundle and SHALL NOT ship raw `.scss` source to the browser.

### Requirement 12: PWA — Installable and Offline-Capable

**User Story:** As a student, I want to install StudyPartner on my phone's home screen and have the app shell still load when I am offline, so that the app feels native and resilient.

#### Acceptance Criteria

1. THE client build SHALL generate a `manifest.webmanifest` containing `name`, `short_name`, `start_url`, `display: standalone`, `background_color`, `theme_color`, and a 192px and 512px icon.
2. THE client SHALL register a service worker (via `vite-plugin-pwa` with the `injectManifest` or `generateSW` strategy) that precaches the app shell (HTML, JS, CSS, icons).
3. WHEN a user visits the app once while online and then loses network, THE service worker SHALL serve the precached app shell and THE app SHALL render a cached login or dashboard view with an "Offline" indicator instead of a browser error page.
4. THE app SHALL be installable on Chrome (desktop and Android) — verified by Chrome's "Install app" prompt being available and Lighthouse PWA category scoring >= 90.
5. THE service worker SHALL NOT cache API responses for `/api/*` in v1 to avoid stale-data bugs; only the static app shell SHALL be cached. (Background sync of mutations is out of scope.)

### Requirement 13: SSL / HTTPS in Production

**User Story:** As a student entering my password, I want all traffic between my browser and the server to be encrypted, so that my credentials and tasks cannot be intercepted.

#### Acceptance Criteria

1. THE production deployment SHALL be served exclusively over HTTPS using the TLS certificate provided automatically by Render.
2. THE Express server SHALL set `app.set('trust proxy', 1)` so that `req.secure` is correct behind Render's load balancer, AND the session cookie's `secure` flag SHALL be `true` in production.
3. WHEN the production server receives an HTTP (non-TLS) request, THE Render platform SHALL redirect it to HTTPS automatically (this is Render default behavior; the app SHALL NOT disable it).
4. THE app SHALL send the `Strict-Transport-Security` header with `max-age=15552000; includeSubDomains` in production responses (configured via `helmet`).
5. IN local development, the app SHALL run over plain HTTP on `localhost` (Vite dev server on 5173, Express on 4000) — local SSL is not required and would complicate the dev loop.

### Requirement 14: Production Deployment (Live Server)

**User Story:** As the instructor grading this project, I want to open a live URL and use the running app, so that I can verify all rubric items in a real environment.

#### Acceptance Criteria

1. THE Express server SHALL serve the built React bundle (`client/dist/`) as static files on the same origin in production; THE client SHALL call API routes via relative paths (`/api/...`) and SHALL NOT require any CORS configuration in production.
2. THE app SHALL be deployed to Render as a single web service with environment variables `MONGODB_URI`, `SESSION_SECRET`, and `NODE_ENV=production` configured in the Render dashboard.
3. THE database SHALL be MongoDB Atlas M0 (free tier) with IP allowlist set to `0.0.0.0/0` (Render does not provide static egress IPs on the free tier) and a dedicated database user with read/write access to one database.
4. THE deployment SHALL be reproducible: a `render.yaml` blueprint OR documented dashboard settings in the README SHALL describe the build command, start command, and required env vars.
5. THE live URL SHALL be reachable, SHALL serve the app over HTTPS, AND SHALL allow signup, login, task CRUD, and logout to work end-to-end against the Atlas database.

### Requirement 15: Source Control and Submission

**User Story:** As the instructor, I want the full source code on GitHub and the live URL pasted in GAP, so that I can review the code and run the app per the rubric.

#### Acceptance Criteria

1. THE repository SHALL be a single monorepo at the project root with `client/` and `server/` workspaces, ONE root `package.json` defining workspace scripts, and ONE root `.gitignore`.
2. THE repository SHALL be pushed to GitHub on a public (or instructor-accessible) repo named exactly `project3-study-partner` (owned by the student's personal GitHub account).
3. THE root `README.md` SHALL document: project description, tech stack, local dev setup (install, env vars, run), production deploy steps, and links to the live URL and the rubric checklist showing which file or commit satisfies each rubric item.
4. THE wireframes SHALL be archived under `docs/wireframes/` (read-only design reference) and SHALL NOT be served by the running app.
5. THE Module 6 dropbox submission in GAP SHALL contain the GitHub repository URL and the live Render URL.
6. SECRETS (`MONGODB_URI`, `SESSION_SECRET`, etc.) SHALL NEVER be committed to the repo; an `.env.example` file SHALL document the required variable names without values.

### Requirement 16: Profile Page (Edit Profile and Change Password)

**User Story:** As a logged-in student, I want a profile page where I can update my name and email and change my password, so that I can keep my account information current and secure without contacting a developer.

> Wireframe note: No wireframe exists for this page in `docs/wireframes/`. The design document (Gate 2) MUST define the layout from scratch, consistent with the visual language of the dashboard and form pages.

#### Acceptance Criteria

1. WHEN the user navigates to `/app/profile`, THE ProfilePage SHALL render two visually distinct sections in a single-column layout: an "Account Information" section showing the user's current name and email, and a "Change Password" section with three password fields.
2. THE "Account Information" section SHALL render editable fields for full name (text, required, 1-100 chars) and email (email, required), pre-populated from `GET /api/auth/me`, alongside a "Save Changes" button that is disabled until at least one field has been modified.
3. WHEN the user submits a name-or-email change, THE UserAPI SHALL re-validate both fields server-side; IF the new email is already in use by a *different* user, THEN THE UserAPI SHALL respond with HTTP 409 and a message of "Email is already in use".
4. IF the user is changing their email address, THEN THE ProfilePage SHALL prompt the user to re-enter their current password before submitting, AND THE UserAPI SHALL verify the password against the stored bcrypt hash before applying the change (rejecting with HTTP 401 "Incorrect password" on mismatch).
5. WHEN a profile update succeeds, THE ProfilePage SHALL display a success toast ("Profile updated") and SHALL refresh the AuthContext so the updated name appears in the navbar.
6. THE "Change Password" section SHALL render three fields — current password, new password, confirm new password — and a "Update Password" button.
7. WHEN the user submits the change-password form, THE UserAPI SHALL verify the current password via bcrypt, SHALL enforce the same new-password rules as signup (>= 8 chars), SHALL reject with HTTP 400 if the new password and confirmation do not match, AND on success SHALL re-hash the new password with bcrypt (cost factor >= 10) and persist it.
8. IF the current password is incorrect, THEN THE UserAPI SHALL respond with HTTP 401 and a message of "Current password is incorrect", AND THE ProfilePage SHALL display the error inline next to the current-password field.
9. WHEN a password change succeeds, THE ProfilePage SHALL display a success toast ("Password updated"), SHALL clear all three password fields, AND THE current session SHALL remain valid (the user is NOT logged out of the active tab). Invalidating *other* active sessions for the same user is documented as out of scope for v1.
10. THE ProfilePage SHALL apply the same client-side and server-side validation pattern used elsewhere in the app (inline field errors, fail-fast on the client, schema re-validation on the server) and SHALL NEVER log or return any password value in plaintext.

## Rubric Traceability

This table maps each Westcliff rubric item to the requirements that satisfy it. Every rubric item must trace to at least one requirement.

| # | Rubric Item | Satisfied By |
|---|---|---|
| 1 | Update and add information on the view | Req 5, 6, 9 |
| 2 | Login with authentication | Req 2 |
| 3 | Form to post data with validation | Req 1, 5, 16 |
| 4 | View on multiple devices (responsive) | Req 10 |
| 5 | React JS | Req 5-9, 14 |
| 6 | Express, MongoDB, Mongoose | Req 1-9, 14 |
| 7 | SASS or LESS | Req 11 |
| 8 | Secured with SSL | Req 13 |
| 9 | Signup, login, logout with auth & authorization | Req 1, 2, 3, 4, 16 |
| 10 | Session & Cookies | Req 2, 3 |
| 11 | PWA | Req 12 |
| 12 | Push to GitHub | Req 15 |
| 13 | Present project on a live server | Req 14, 15 |
