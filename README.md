# Personal Health Tracker

**Health tracking for you and your pets.** A multi-user web app for tracking medication refills, lab results and your pets' medicines, with an AI explainer for lab results.

**Live app:** https://personal-health-tracker-web.onrender.com  
**API docs:** https://personal-health-tracker-igxm.onrender.com/docs

## Try it

Open the [live app](https://personal-health-tracker-web.onrender.com/) and click **Try the demo**. No sign-up is needed. It signs you into a sample account with medicines, lab results and two pets (each with their own medicines), which resets every time someone clicks the button.

The app runs on Render's free plan, so the first request after a quiet period can take up to a minute while the server wakes up.

## Screenshots

| Sign in | Home | Medicines |
|---|---|---|
| ![Sign-in page with the demo button](docs/screenshots/signin.png) | ![Home page with refill alerts](docs/screenshots/home.png) | ![Medicines with supply bars and refill alerts](docs/screenshots/medicines.png) |

| Lab results | AI lab explainer |
|---|---|
| ![Lab results with range bars](docs/screenshots/labresults.png) | ![AI explanation of a lab result](docs/screenshots/labresultswithexplain.png) |

| Your pets | A pet's medicines |
|---|---|
| ![Pets page](docs/screenshots/pets.png) | ![Pet page with medicines and refill alerts](docs/screenshots/petsmeds.png) |

## Why I built it

Managing one long-term prescription meant juggling three separate sites: one for doctor appointments, one for the pharmacy, and one for lab results. This app brings that information into a single account: it works out when each prescription is running low, flags lab results outside their reference range, explains them in plain English, and keeps every user's data separate. Pets need the same care, so each pet gets its own medicines and refill alerts too.

## Features

- **Accounts:** sign up with a first name, sign in and sign out; passwords hashed with bcrypt
- **Secure by design:** JWT access tokens checked on every protected request, and every query scoped to the signed-in user, so people only ever see their own data
- **Home:** a personal greeting, summary tiles, and a "needs your attention" list of medicines due for a refill
- **Medicines:** add and remove medicines, with a supply bar showing how many days are left
- **Refill alerts:** works out when each supply runs low, and whether to call the pharmacy or book a doctor's (or, for pets, a vet's) appointment
- **Lab results:** add and remove results, and see where each one sits against its reference range
- **AI lab explainer:** one click explains a result in plain English, grounded in a curated knowledge base, with a disclaimer. It refuses tests it has no trusted information on, and falls back to a safe message if the AI provider is unavailable
- **Pets:** add pets, open each pet's page, and track their medicines with the same supply bars and alerts
- **Designed for people managing their health:** calm colours, large text and buttons, and a layout that works on phones (tabs move to the bottom) and laptops

## Architecture

```mermaid
flowchart LR
    U[Browser] --> F[React frontend<br/>Vite, React Router<br/>Render static site]
    F -->|JSON over HTTPS<br/>JWT in Authorization header| B[FastAPI backend<br/>Render web service]
    B -->|parameterized SQL| D[(PostgreSQL<br/>Neon)]
    B -->|test name, value, range only| G[Gemini API]
```

## Built with

- **Frontend:** React, React Router, Vite
- **Backend:** Python, FastAPI, Pydantic
- **Database:** PostgreSQL on Neon (psycopg 3)
- **AI:** Google Gemini (`google-genai`)
- **Security:** bcrypt (passlib), JWT (PyJWT), CORS limited to the app's own frontend
- **Testing and CI:** pytest, GitHub Actions with a PostgreSQL service container
- **Hosting:** Render (static site and web service), deployed automatically on every merge to `main`

## API endpoints

| Method | Path | Description | Auth |
|---|---|---|---|
| GET | `/` | Health check | No |
| POST | `/signup` | Create an account (first name, email, password) | No |
| POST | `/login` | Sign in and receive a JWT | No |
| POST | `/demo` | Reset the demo account and sign in as the demo user | No |
| GET | `/medications` | List my own medicines, with refill alerts | Yes |
| GET | `/medications/alerts` | List my medicines that need a refill now | Yes |
| POST | `/medications` | Add a medicine | Yes |
| DELETE | `/medications/{medication_id}` | Remove one of my (or my pet's) medicines | Yes |
| GET | `/labs` | List my lab results, with range checks | Yes |
| POST | `/labs` | Add a lab result | Yes |
| DELETE | `/labs/{lab_id}` | Remove one of my lab results | Yes |
| POST | `/labs/{lab_id}/explain` | Explain a lab result in plain English (AI) | Yes |
| GET | `/pets` | List my pets | Yes |
| POST | `/pets` | Add a pet | Yes |
| GET | `/pets/{pet_id}` | Get one of my pets | Yes |
| DELETE | `/pets/{pet_id}` | Remove a pet (and its medicines) | Yes |
| GET | `/pets/{pet_id}/medications` | List a pet's medicines | Yes |
| POST | `/pets/{pet_id}/medications` | Add a medicine for a pet | Yes |

## Project structure

```
main.py              FastAPI app, routes, CORS and token check
auth.py              Sign-up, sign-in, password hashing, JWT
storage.py           PostgreSQL tables and queries
user.py              User model
med_refill.py        Medicine model and refill-alert logic
lab_record.py        Lab result model and range check
pet.py               Pet model
lab_knowledge.py     Curated knowledge base for the AI explainer
lab_explainer.py     Prompt, guardrails and fallback for the AI explainer
demo.py              Demo account: resets the sample data behind "Try the demo"
tests/               pytest suite (unit and integration)
.github/workflows/   CI: runs the tests on every push and pull request
frontend/            React app (Vite)
  src/api.js           One place for all API calls
  src/Layout.jsx       Header and tabs shared by every signed-in page
  src/MedicationCard.jsx  Medicine card shared by the medicines and pet pages
  src/pages/           Sign in, sign up, Home, Medicines, Lab results, Pets, a pet's page and the add forms
```

## Running locally

**Backend:**

Create a `.env` file in the project root (it is git-ignored; never commit it):

```
DATABASE_URL=postgresql://...        # development database
TEST_DATABASE_URL=postgresql://...   # a separate database used only by the tests
SECRET_KEY=any-long-random-string
GEMINI_API_KEY=...
GEMINI_MODEL=...
```

Install and start:

```
python -m pip install -r requirements-dev.txt
python -m uvicorn main:app --reload
```

Tables are created automatically on startup. API docs: http://127.0.0.1:8000/docs

**Frontend:**

```
cd frontend
npm install
npm run dev
```

Then open http://localhost:5173.

bcrypt is pinned to 3.2.2 because newer versions aren't compatible with passlib 1.7.4.

## Tests

```
python -m pytest -v
```

- **34 tests**, unit and integration, run against an isolated test database that is wiped before every test.
- The test setup refuses to run unless the database URL contains `test`, so tests can never touch real data.
- The AI call is mocked, so tests are fast, free and never depend on an outside service.
- Ownership is tested throughout: another user always gets `404` for your medicines, labs, pets and pets' medicines.
- **GitHub Actions** runs the suite on every push and pull request. `main` is protected: a pull request can only be merged when CI passes.

## Design decisions

- **The AI never decides whether a result is normal.** Low / in range / high is computed in code from the value and the report's range. The model only explains, so the answer the user relies on is predictable and testable.
- **Minimal data to the AI.** The prompt contains only the test name, value and reference range: never doctor's notes or anything about the user.
- **Grounded, with guardrails.** Explanations come from a curated, source-checked knowledge base. For a test it doesn't know, the app says so instead of guessing. Rules block diagnosis and medication advice, and a provider outage returns a safe message instead of an error.
- **`404`, not `403`, for other users' data.** "Forbidden" would confirm the item exists. Every query is scoped to the signed-in user.
- **Pet medicines reuse the medications table.** A nullable `pet_id` foreign key (`ON DELETE CASCADE`) marks a pet's medicine, so refill logic, alerts and delete work for pets without duplicate code. Adding a medicine to a pet first checks the pet belongs to the user.
- **Explicit column lists instead of `SELECT *`,** so adding a column can never shift values into the wrong field.
- **Configuration lives in environment variables.** When the original database provider expired, moving to Neon needed no code changes.
- **Demo account.** It has a random password, so it can only be entered through the demo button, and its reset deletes old data in one transaction before seeding fresh data.

## Security notes

- Passwords are never stored in plain text, only bcrypt hashes, and responses never include them.
- The database URL, JWT secret and AI key live in environment variables, never in the code.
- The API only accepts browser requests from the app's own frontend (CORS).
- Only a first name is collected: the app stores no more personal information than it needs.

## Known limitations and what's next

- The AI knowledge base covers 12 common tests and uses keyword matching. Next: a larger knowledge base with embedding-based retrieval.
- Input validation is minimal for medicines and labs (for example, implausible values are accepted). Next: per-field limits and per-test plausibility checks.
- Pet medicines don't appear on the Home page alerts yet.
- Pet lab results aren't supported yet, and the AI explainer will never be used for pets: its knowledge base covers human reference ranges.
- Planned: health-check endpoint with structured logging, database indexes and caching of AI explanations, frontend tests, edit a medicine, refill history.

> This app gives general information only and is not medical advice.
