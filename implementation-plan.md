# Implementation Plan: AI-Powered Restaurant Recommendation System

> Phase-wise build plan derived from [context.md](./context.md) and [architecture.md](./architecture.md), restructured to separate Backend and Frontend development into distinct phases with an emphasis on a high-quality frontend user experience.

---

## Table of Contents

1. [Plan Overview](#plan-overview)
2. [Phase Summary](#phase-summary)
3. [Phase 0 — Project Setup & Foundation [COMPLETED]](#phase-0--project-setup--foundation-completed)
4. [Phase 1 — Data Layer [COMPLETED]](#phase-1--data-layer-completed)
5. [Phase 2 — Filtering Pipeline [COMPLETED]](#phase-2--filtering-pipeline-completed)
6. [Phase 3 — Groq LLM Integration [COMPLETED]](#phase-3--groq-llm-integration-completed)
7. [Phase 4 — Backend API & Intelligence Orchestration [ACTIVE]](#phase-4--backend-api--intelligence-orchestration-active)
8. [Phase 5 — Premium Frontend & User Experience [ACTIVE]](#phase-5--premium-frontend--user-experience-active)
9. [Phase 6 — Resilience, Security & Observability](#phase-6--resilience-security--observability)
10. [Phase 7 — Testing & Validation](#phase-7--testing--validation)
11. [Phase 8 — Documentation & Deployment](#phase-8--documentation--deployment)
12. [Dependency Graph](#dependency-graph)
13. [Success Criteria Mapping](#success-criteria-mapping)
14. [Risks & Mitigations](#risks--mitigations)

---

## Plan Overview

This plan implements a **Zomato-inspired restaurant recommendation system** using a pre-filtered dataset combined with Groq LLM ranking. The remaining implementation is structured into two main tracks:
1. **Backend Phase (Phase 4)**: Building the FastAPI endpoint, request orchestrator, and fallback systems.
2. **Frontend Phase (Phase 5)**: Building a beautiful, premium, responsive React user interface featuring glassmorphic components, fluid search feedback, dynamic sliders, autocomplete features, animations, and recommendation search logs.

---

## Phase Summary

| Phase | Name | Status | Key Deliverable |
|-------|------|--------|-----------------|
| 0 | Project Setup & Foundation | Completed | Repo scaffold, env config, project structure |
| 1 | Data Layer | Completed | Loaded, preprocessed, cached restaurant dataset |
| 2 | Filtering Pipeline | Completed | Composable filters returning bounded candidate sets |
| 3 | Groq LLM Integration | Completed | Ranked recommendations with explanations via Groq |
| 4 | Backend API & Orchestration | Active | `POST /api/v1/recommend` end-to-end backend + Fallbacks |
| 5 | Premium Frontend & UX | Active | High-fidelity Glassmorphic React UI + Animations + History |
| 6 | Resilience, Security & Observability | Pending | Rate limiting, input sanitization, structured logging |
| 7 | Testing & Validation | Pending | Unit, integration, and E2E visual QA |
| 8 | Documentation & Deployment | Pending | README updates, Docker orchestration |

---

## Phase 0 — Project Setup & Foundation [COMPLETED]
*Completed - Setup virtual environment, FastAPI base, and Vite React configuration.*

## Phase 1 — Data Layer [COMPLETED]
*Completed - Hugging Face dataset loading, parsing, cleaning, caching, and repository query interfaces.*

## Phase 2 — Filtering Pipeline [COMPLETED]
*Completed - Location, budget, cuisine, rating filters, and relaxation strategies.*

## Phase 3 — Groq LLM Integration [COMPLETED]
*Completed - Groq client interface, prompt builders, JSON response parsers, and anti-hallucination guards.*

---

## Phase 4 — Backend API & Intelligence Orchestration [ACTIVE]

**Goal:** Wire the data, filtering, and LLM layers together inside a central coordinator and expose REST API endpoints.

**Duration:** 2 days

### Tasks

#### 4.1 Orchestrator (`backend/app/orchestrator.py`)
- [ ] Implement central recommendation orchestrator:
  1. Accept `UserPreferences` input.
  2. Normalize and validate input preferences.
  3. Query `FilterPipeline` to extract candidates (up to 25).
  4. If candidate set is empty, return a graceful 404 response with relaxation suggestions.
  5. Build system and user prompt containing filtered candidate JSON.
  6. Execute Groq completion via `GroqClient`.
  7. Parse results to JSON using `ResponseParser`.
  8. Run results through `HallucinationGuard` to cross-validate restaurant names.
  9. Format and return `RecommendationResponse`.
- [ ] Add a robust fallback mode: If Groq fails (network, rate limit, credentials), fallback to returning the top 5 candidates sorted strictly by rating, complete with standard template-based reasons (e.g. *"Highly-rated cuisine in location matching your budget"*).

#### 4.2 API Routes (`backend/app/api/routes.py`)
- [ ] Implement endpoint handlers:
  - `POST /api/v1/recommend`: Accepts `UserPreferences` and triggers the orchestrator.
  - `GET /api/v1/meta`: Returns a lists of unique locations and popular cuisines present in the database (to dynamically populate dropdowns on the frontend).
- [ ] Map CORS middleware to allow requests from the React frontend origins.

#### 4.3 App Configuration (`backend/app/main.py`)
- [ ] Initialize and mount api routes from `api/routes.py`.
- [ ] Setup standard exception handler to intercept validation errors and return descriptive JSON error responses.

### Deliverables
- Fully functional backend recommendation API at `http://localhost:8000/api/v1/recommend`.
- Metadata endpoints for dynamic search parameters.
- Robust model failure fallbacks.

---

## Phase 5 — Premium Frontend & User Experience [ACTIVE]

**Goal:** Design and build a visually stunning, premium React application using Tailwind CSS, high-end typography, glassmorphism, micro-animations, autocomplete fields, and recommendation histories.

**Duration:** 3–4 days

### Tasks

#### 5.1 Style Foundation (`frontend/src/index.css` & `frontend/index.html`)
- [ ] Import premium fonts from Google Fonts (e.g. `Outfit` or `Plus Jakarta Sans` for headers, `Inter` for regular text).
- [ ] Define custom classes in `index.css`:
  - Glassmorphic panels (`backdrop-blur-md bg-white/10 border border-white/20`).
  - Keyframe shimmer animations for skeleton loaders.
  - Custom scrollbars and glowing gradient text classes.

#### 5.2 Form Components (`frontend/src/components/...`)
- [ ] **Autocomplete Location Selector (`LocationSelector.tsx`)**:
  - A beautiful input field with dropdown suggestions fetched from `GET /api/v1/meta` (or cached top cities). Supports keyboard navigation (arrow keys + Enter).
- [ ] **Multi-select Cuisine Chips (`CuisineSelector.tsx`)**:
  - Interactive multiselect input where users can select multiple cuisines. Selected options appear as colored chips with a remove button, alongside a searchable list of popular items.
- [ ] **Budget Card Selector (`BudgetSelector.tsx`)**:
  - Custom glassmorphic cards representing Low, Medium, and High budgets with descriptive range info and custom SVG icons (e.g., wallet, food plate, premium chef hat).
- [ ] **Stars Rating Input (`RatingSlider.tsx`)**:
  - An interactive slider or gold stars input where moving the slider displays visual indicators and helper tags (e.g., "★ 4.0+ Highly Recommended").
- [ ] **Additional Preference Chips (`AdditionalTags.tsx`)**:
  - Flexbox grid of toggleable tags (e.g., "Rooftop", "Romantic", "Family-friendly", "Live Music") with spring transition scaling when clicked.

#### 5.3 Loader & Empty States (`frontend/src/components/...`)
- [ ] **Visual Progress Loader (`Loader.tsx`)**:
  - A premium glassmorphic overlay during request processing that displays a custom spinner and list of checked items that light up sequentially (e.g. "✔ Applying filters...", "✔ Analyzing restaurant data...", "✔ Consulting AI Guide...").
- [ ] **Relaxation Empty State (`EmptyState.tsx`)**:
  - When no matching restaurants are found, display suggestions from the backend with interactive buttons allowing users to relax their filters in one click (e.g., *"No 4.5+ Italian spots in Bangalore. Click to try rating 4.0+"*).

#### 5.4 Recommendation Cards (`frontend/src/components/RecommendationCard.tsx`)
- [ ] Design premium, double-sided or highly structured cards featuring:
  - Big ranking badges (e.g., `#1`, `#2`) with glowing gradient colors.
  - Visual metrics: star ratings, price indicators (`₹₹`), cuisines list.
  - A dedicated AI explanation bubble highlighted with distinct styling.
  - Micro-interactions (hover zoom-in, click-to-expand details).

#### 5.5 App Hub & Saved Search Logs (`frontend/src/App.tsx`)
- [ ] Create a split-screen viewport layout for larger screens (Input controls on left pane, results/loading/empty-states on the right pane).
- [ ] Build a collapsible side panel for **Recent Searches** using LocalStorage, enabling users to re-apply previous configurations instantly.
- [ ] Support visual light/dark mode toggling, styled with dark slates and orange accents for the premium Zomato-themed branding.

### Deliverables
- Fully responsive, production-ready React client with interactive controls.
- Dynamic loaders, error states, and filter relaxation actions.
- LocalStorage integration for search history.

---

## Phase 6 — Resilience, Security & Observability
- [ ] Implement rate limiting on FastAPI endpoints using `slowapi` or standard middleware.
- [ ] Sanitize free-text input fields to mitigate potential prompt injections.
- [ ] Setup structured, color-coded logging for backend requests tracking latency, candidates size, and Groq status.

## Phase 7 — Testing & Validation
- [ ] Unit test backend routes, orchestrator, and filter-relaxation logic.
- [ ] Write integration test verifying LLM API mocking.
- [ ] Perform UI validation using automated checks or manual visual review of component rendering across different resolutions.

## Phase 8 — Documentation & Deployment
- [ ] Finalize `README.md` with docker execution and api specifications.
- [ ] Optional: Create `docker-compose.yml` defining multi-container backend/frontend startup.

---

## Dependency Graph

```mermaid
flowchart TD
    P0[Phase 0: Setup] --> P1[Phase 1: Data Layer]
    P1 --> P2[Phase 2: Filtering]
    P2 --> P3[Phase 3: Groq LLM]
    P3 --> P4[Phase 4: API & Orchestration]
    P4 --> P5[Phase 5: Premium Frontend]
    P4 --> P6[Phase 6: Resilience & Security]
    P5 --> P7[Phase 7: Testing]
    P6 --> P7
    P7 --> P8[Phase 8: Docs & Deploy]
```

---

## Success Criteria Mapping

| # | Success Criterion (context.md) | Implemented In | Verified In |
|---|------------------------------|----------------|-------------|
| 1 | User specifies preferences → tailored suggestions | Phase 4 (API), Phase 5 (UI) | Phase 7 E2E |
| 2 | Recommendations grounded in real data | Phase 2 (filter), Phase 3 (guard) | Phase 7 integration |
| 3 | Each suggestion has AI explanation | Phase 3 (Groq prompts) | Phase 7 assertion |
| 4 | Readable, user-friendly format | Phase 5 (UI cards) | Phase 7 + visual review |

---

## Risks & Mitigations

| Risk | Impact | Mitigation | Phase |
|------|--------|------------|-------|
| Groq rate limits or API key errors | Blocks recommendations | Heuristic rating-based fallback system | 4, 6 |
| No restaurants match preferences | Frustrating UX | Auto-suggest relaxed criteria with single-click adjust buttons | 2, 5 |
| UI feels slow during API calls | Poor UX | Custom progressive checklist animation keeps users engaged | 5 |
| Input injection via free-text | Security concern | Strict input regex checks, sanitization, and Pydantic validation | 4, 6 |
