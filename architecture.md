# Architecture: AI-Powered Restaurant Recommendation System

> Derived from [context.md](./context.md)

---

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [High-Level System Diagram](#high-level-system-diagram)
3. [Component Architecture](#component-architecture)
4. [Data Architecture](#data-architecture)
5. [Request Lifecycle](#request-lifecycle)
6. [Filtering Pipeline](#filtering-pipeline)
7. [LLM Integration Architecture](#llm-integration-architecture)
8. [Prompt Engineering Strategy](#prompt-engineering-strategy)
9. [API Design](#api-design)
10. [Frontend Architecture](#frontend-architecture)
11. [Technology Stack](#technology-stack)
12. [Deployment Architecture](#deployment-architecture)
13. [Error Handling & Resilience](#error-handling--resilience)
14. [Security Considerations](#security-considerations)
15. [Performance & Scalability](#performance--scalability)
16. [Observability](#observability)
17. [Future Extensions](#future-extensions)

---

## Architecture Overview

The system follows a **layered, pipeline-based architecture** that separates concerns into five distinct tiers:

| Layer | Purpose |
|-------|---------|
| Presentation | Collect user preferences and render recommendations |
| Application | Orchestrate the recommendation workflow |
| Filtering | Deterministically narrow the candidate restaurant set |
| Intelligence | Groq LLM-based ranking, explanation, and summarization |
| Data | Load, preprocess, cache, and serve restaurant records |

**Core design principle:** Structured filtering happens *before* LLM invocation. The Groq LLM receives a bounded, pre-filtered candidate set — never the full dataset — to minimize cost, latency, and hallucination risk.

**LLM provider:** [Groq](https://groq.com/) — used for fast inference when ranking restaurants and generating explanations.

---

## High-Level System Diagram

```mermaid
flowchart TB
    subgraph Presentation Layer
        UI[Web UI / CLI]
    end

    subgraph Application Layer
        API[Recommendation API]
        ORCH[Orchestrator]
    end

    subgraph Filtering Layer
        VAL[Input Validator]
        LOC[Location Filter]
        BUD[Budget Filter]
        CUI[Cuisine Filter]
        RAT[Rating Filter]
        CTX[Context Builder]
    end

    subgraph Intelligence Layer
        PROMPT[Prompt Builder]
        LLM[Groq API]
        PARSE[Response Parser]
    end

    subgraph Data Layer
        HF[(Hugging Face Dataset)]
        CACHE[(In-Memory / File Cache)]
        REPO[Restaurant Repository]
    end

    UI -->|User Preferences| API
    API --> ORCH
    ORCH --> VAL
    VAL --> LOC --> BUD --> CUI --> RAT
    RAT --> CTX
    CTX -->|Filtered Candidates + Preferences| PROMPT
    PROMPT --> LLM
    LLM -->|Raw Response| PARSE
    PARSE -->|Structured Recommendations| ORCH
    ORCH --> API
    API --> UI

    REPO --> LOC
    REPO --> BUD
    REPO --> CUI
    REPO --> RAT
    HF -->|Initial Load| REPO
    REPO --> CACHE
```

---

## Component Architecture

### 1. Presentation Layer (UI)

**Responsibility:** Capture user preferences and display ranked recommendations with AI explanations.

```
┌─────────────────────────────────────────┐
│              Presentation Layer          │
├─────────────────────────────────────────┤
│  PreferenceForm                         │
│    ├── LocationSelector                 │
│    ├── BudgetSelector (low/med/high)    │
│    ├── CuisineSelector                  │
│    ├── RatingSlider                     │
│    └── AdditionalPreferences (tags)     │
│                                         │
│  RecommendationResults                  │
│    ├── SummaryCard (optional LLM summary)│
│    └── RecommendationCard[]             │
│          ├── RestaurantName             │
│          ├── Cuisine / Rating / Cost    │
│          └── AIExplanation              │
└─────────────────────────────────────────┘
```

**Inputs:** User interaction events  
**Outputs:** Validated preference payload sent to Application Layer

---

### 2. Application Layer (Orchestrator + API)

**Responsibility:** Coordinate the end-to-end recommendation pipeline and expose a single entry point.

| Module | Role |
|--------|------|
| `RecommendationAPI` | HTTP/REST or CLI entry point |
| `Orchestrator` | Sequences filter → prompt → LLM → parse → respond |
| `InputValidator` | Validates and normalizes user preference schema |
| `ResponseFormatter` | Maps parsed LLM output to display schema |

**Orchestrator pseudoflow:**

```
1. Receive UserPreferences
2. Validate & normalize input
3. Invoke FilterPipeline → CandidateSet
4. If CandidateSet is empty → return graceful "no matches" response
5. Build LLM prompt from CandidateSet + UserPreferences
6. Call Groq API
7. Parse & validate LLM response against CandidateSet (anti-hallucination)
8. Format and return RecommendationResponse
```

---

### 3. Filtering Layer

**Responsibility:** Deterministically reduce the full dataset to a relevant candidate subset before LLM processing.

```mermaid
flowchart LR
    FULL[Full Dataset\n~N restaurants] --> F1[Location Match]
    F1 --> F2[Budget Range]
    F2 --> F3[Cuisine Match]
    F3 --> F4[Min Rating]
    F4 --> F5[Top-K Cap\nmax 20-30 candidates]
    F5 --> CAND[Candidate Set]
```

| Filter | Logic |
|--------|-------|
| Location | Exact or fuzzy match on city/area field |
| Budget | Map `low` / `medium` / `high` to cost-for-two ranges derived from dataset distribution |
| Cuisine | Substring or token match on cuisine field (handles multi-cuisine entries) |
| Min Rating | `rating >= min_rating` |
| Top-K Cap | Limit candidates sent to LLM (e.g., top 20 by rating within budget) |

**Budget mapping (example — calibrate from dataset):**

| Budget Tier | Cost for Two (INR) |
|-------------|-------------------|
| low | ≤ 500 |
| medium | 501 – 1500 |
| high | > 1500 |

---

### 4. Intelligence Layer (Groq LLM)

**Responsibility:** Rank filtered candidates, generate human-readable explanations, and optionally produce a summary via the **Groq API**.

| Module | Role |
|--------|------|
| `PromptBuilder` | Assembles system + user prompts with structured candidate JSON |
| `GroqClient` | Calls Groq chat completions via the official `groq` Python SDK |
| `ResponseParser` | Extracts structured JSON from Groq LLM output |
| `HallucinationGuard` | Validates returned restaurant names exist in CandidateSet |

**LLM responsibilities (in scope):**

- Rank restaurants by fit to user preferences
- Write 1–2 sentence explanation per recommendation
- Optionally summarize the overall selection

**LLM responsibilities (out of scope):**

- Inventing restaurants not in the candidate set
- Filtering by location/budget (handled upstream)

---

### 5. Data Layer

**Responsibility:** Load, preprocess, cache, and query the Zomato dataset.

| Module | Role |
|--------|------|
| `DatasetLoader` | Fetches `ManikaSaini/zomato-restaurant-recommendation` from Hugging Face |
| `Preprocessor` | Cleans fields, normalizes ratings/costs, parses cuisine strings |
| `RestaurantRepository` | In-memory query interface over preprocessed records |
| `CacheManager` | Persists preprocessed data locally to avoid re-downloading |

**Dataset source:**

- Platform: Hugging Face
- Dataset ID: `ManikaSaini/zomato-restaurant-recommendation`
- URL: https://huggingface.co/datasets/ManikaSaini/zomato-restaurant-recommendation

**Core entity fields (extracted from dataset):**

| Field | Type | Usage |
|-------|------|-------|
| `name` | string | Display, LLM grounding key |
| `location` | string | Location filter |
| `cuisine` | string | Cuisine filter, display |
| `cost_for_two` | number | Budget filter, display |
| `rating` | number | Rating filter, display, ranking signal |
| `address` | string | Optional display |
| `rest_type` | string | Optional (e.g., casual dining) |

---

## Data Architecture

### Entity Relationship (Logical)

```mermaid
erDiagram
    USER_PREFERENCES ||--o{ RECOMMENDATION_REQUEST : triggers
    RECOMMENDATION_REQUEST ||--|| CANDIDATE_SET : produces
    CANDIDATE_SET ||--|{ RESTAURANT : contains
    CANDIDATE_SET ||--|| LLM_PROMPT : feeds
    LLM_PROMPT ||--|| LLM_RESPONSE : generates
    LLM_RESPONSE ||--|{ RECOMMENDATION : contains
    RECOMMENDATION }|--|| RESTAURANT : references

    USER_PREFERENCES {
        string location
        enum budget
        string cuisine
        float min_rating
        string[] additional
    }

    RESTAURANT {
        string name
        string location
        string cuisine
        float rating
        number cost_for_two
    }

    RECOMMENDATION {
        string restaurant_name
        string cuisine
        float rating
        string estimated_cost
        string explanation
        int rank
    }
```

### Data Flow Diagram

```mermaid
sequenceDiagram
    actor User
    participant UI
    participant API
    participant Filter
    participant Repo as Restaurant Repo
    participant Prompt as Prompt Builder
    participant LLM as Groq API
    participant Guard as Hallucination Guard

    User->>UI: Submit preferences
    UI->>API: POST /recommend
    API->>Filter: Apply filters
    Filter->>Repo: Query by location, budget, cuisine, rating
    Repo-->>Filter: Matching restaurants
    Filter-->>API: CandidateSet (≤ K items)

    alt No candidates
        API-->>UI: Empty result + suggestion to relax filters
    else Has candidates
        API->>Prompt: Build prompt(CandidateSet, Preferences)
        Prompt->>LLM: Send structured prompt
        LLM-->>Prompt: JSON response
        Prompt->>Guard: Validate names against CandidateSet
        Guard-->>API: Verified Recommendation[]
        API-->>UI: RecommendationResponse
        UI-->>User: Display ranked cards
    end
```

---

## Request Lifecycle

```
┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐
│  INPUT   │───▶│  FILTER  │───▶│  PROMPT  │───▶│   LLM    │───▶│  OUTPUT  │
│          │    │          │    │  BUILD   │    │  CALL    │    │  FORMAT  │
└──────────┘    └──────────┘    └──────────┘    └──────────┘    └──────────┘
     │               │                │                │                │
  Validate       Deterministic      Structured       Rank +          Parse +
  Normalize      SQL-like         JSON in          Explain          Validate
                 filters            prompt           Summarize        Render
```

**Stage timings (target):**

| Stage | Target Latency |
|-------|---------------|
| Input validation | < 10 ms |
| Filtering | < 50 ms |
| Prompt build | < 10 ms |
| Groq LLM call | 0.3–2 s (Groq LPU inference) |
| Parse + validate | < 50 ms |
| **Total** | **~0.5–3 s** |

---

## Filtering Pipeline

### Pipeline Design

The filter pipeline is implemented as a **chain of composable filter stages**, each accepting and returning a list of restaurant records.

```python
# Conceptual interface
class FilterStage(Protocol):
    def apply(self, restaurants: list[Restaurant], prefs: UserPreferences) -> list[Restaurant]: ...

# Pipeline composition
pipeline = FilterPipeline([
    LocationFilter(),
    BudgetFilter(budget_ranges=BUDGET_RANGES),
    CuisineFilter(fuzzy=True),
    RatingFilter(),
    TopKFilter(k=25, sort_by="rating"),
])
```

### Filter Relaxation Strategy

When zero candidates remain after strict filtering, the orchestrator can optionally relax constraints in priority order:

1. Lower `min_rating` by 0.5
2. Expand budget tier by one step
3. Broaden cuisine match to partial/related cuisines
4. Return empty with user-facing guidance

---

## LLM Integration Architecture

### Groq as the LLM Provider

All recommendation intelligence runs through **Groq's hosted inference API**, which delivers low-latency responses suitable for interactive restaurant search.

| Setting | Value |
|---------|-------|
| Provider | [Groq](https://groq.com/) |
| SDK | `groq` (official Python client) |
| Default model | `llama-3.3-70b-versatile` |
| Fast fallback model | `llama-3.1-8b-instant` |
| API endpoint | `https://api.groq.com/openai/v1/chat/completions` |
| Auth | `GROQ_API_KEY` environment variable |

### Client Design

```mermaid
classDiagram
    class LLMClient {
        <<interface>>
        +complete(messages: list) LLMResponse
    }
    class GroqClient {
        -client: Groq
        -model: str
        +complete(messages: list) LLMResponse
    }

    LLMClient <|.. GroqClient
```

The `LLMClient` interface keeps orchestration logic decoupled from Groq-specific details, while **Groq is the sole production provider** for this project.

**Example Groq client usage:**

```python
from groq import Groq

client = Groq(api_key=os.environ["GROQ_API_KEY"])

response = client.chat.completions.create(
    model="llama-3.3-70b-versatile",
    messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ],
    response_format={"type": "json_object"},
    temperature=0.3,
)
```

### Anti-Hallucination Guard

After LLM response parsing, every `restaurant_name` in the output is cross-checked against the candidate set:

```
FOR each recommendation IN llm_output:
    IF recommendation.name NOT IN candidate_names:
        DROP or FLAG recommendation
RETURN validated recommendations only
```

This enforces success criterion #2: recommendations grounded in real dataset entries.

### Token Budget Management

| Parameter | Recommended Value |
|-----------|-------------------|
| Max candidates in prompt | 20–30 |
| Fields per candidate | name, cuisine, rating, cost_for_two |
| Max recommendations returned | 5 |
| Response format | Structured JSON (enforced via prompt + parser) |

---

## Prompt Engineering Strategy

### System Prompt (Template)

```
You are a restaurant recommendation assistant for an app similar to Zomato.
You will receive a user's preferences and a list of real restaurants from our database.
Your job is to:
1. Rank the top {N} restaurants that best match the user's preferences.
2. Write a brief, friendly explanation (1-2 sentences) for each pick.
3. Optionally provide a one-sentence summary of the overall selection.

Rules:
- ONLY recommend restaurants from the provided list. Never invent restaurants.
- Return valid JSON matching the specified schema.
- Consider additional preferences (e.g., family-friendly) when ranking.
```

### User Prompt (Template)

```
User Preferences:
- Location: {location}
- Budget: {budget}
- Cuisine: {cuisine}
- Minimum Rating: {min_rating}
- Additional: {additional_preferences}

Available Restaurants:
{json_array_of_candidates}

Return JSON:
{
  "summary": "...",
  "recommendations": [
    {
      "restaurant_name": "...",
      "cuisine": "...",
      "rating": 4.2,
      "estimated_cost": "...",
      "explanation": "...",
      "rank": 1
    }
  ]
}
```

### Prompt Design Principles

| Principle | Rationale |
|-----------|-----------|
| Structured JSON output | Enables reliable parsing |
| Explicit "do not invent" rule | Reduces hallucination |
| Bounded candidate list | Controls token cost |
| Include all preference fields | Gives LLM full context for ranking |
| Rank field in schema | Preserves ordering through parse step |

---

## API Design

### Endpoint

```
POST /api/v1/recommend
```

### Request Body

```json
{
  "location": "Bangalore",
  "budget": "medium",
  "cuisine": "Italian",
  "min_rating": 4.0,
  "additional": ["family-friendly"]
}
```

### Response Body

```json
{
  "summary": "Here are three great Italian spots in Bangalore that fit a medium budget.",
  "recommendations": [
    {
      "restaurant_name": "Truffles",
      "cuisine": "Italian, Cafe",
      "rating": 4.5,
      "estimated_cost": "₹800 for two",
      "explanation": "Highly rated Italian cafe with a relaxed atmosphere, ideal for families.",
      "rank": 1
    }
  ],
  "meta": {
    "candidates_considered": 18,
    "filters_applied": ["location", "budget", "cuisine", "rating"]
  }
}
```

### Error Responses

| Status | Condition |
|--------|-----------|
| `400` | Invalid input (missing location, invalid budget enum) |
| `404` | No restaurants match filters (with relaxation suggestions) |
| `502` | Groq API failure |
| `500` | Internal server error |

---

## Frontend Architecture

### Recommended Structure

```
frontend/
├── components/
│   ├── PreferenceForm/
│   │   ├── LocationSelector.tsx
│   │   ├── BudgetSelector.tsx
│   │   ├── CuisineSelector.tsx
│   │   ├── RatingSlider.tsx
│   │   └── AdditionalTags.tsx
│   └── RecommendationResults/
│       ├── SummaryCard.tsx
│       └── RecommendationCard.tsx
├── hooks/
│   └── useRecommendations.ts
├── services/
│   └── api.ts
├── types/
│   └── index.ts
└── App.tsx
```

### UI State Machine

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Loading : Submit preferences
    Loading --> Success : Recommendations received
    Loading --> Empty : No matches found
    Loading --> Error : API/LLM failure
    Success --> Idle : New search
    Empty --> Idle : Adjust filters
    Error --> Loading : Retry
```

### Display Requirements (from context)

Each recommendation card must show:

- Restaurant Name
- Cuisine
- Rating
- Estimated Cost
- AI-generated explanation

---

## Technology Stack

### Recommended Stack

| Layer | Technology | Rationale |
|-------|-----------|-----------|
| Backend | Python (FastAPI) | Strong ML/data ecosystem, async support |
| Data loading | `datasets` (Hugging Face) | Native HF dataset integration |
| Data processing | `pandas` | Efficient filtering and preprocessing |
| LLM | Groq (`llama-3.3-70b-versatile`) | Fast inference, JSON mode, strong reasoning at low latency |
| LLM SDK | `groq` Python package | Official Groq client; OpenAI-compatible API |
| Frontend | React + TypeScript | Component-based UI, type safety |
| Styling | Tailwind CSS | Rapid, responsive UI development |
| Caching | Local JSON / SQLite | Avoid re-downloading dataset on restart |

### Alternative Stack (Lightweight / Prototype)

| Layer | Technology |
|-------|-----------|
| Backend + UI | Streamlit or Gradio |
| Data | Hugging Face `datasets` |
| LLM | Groq API |

Suitable for rapid prototyping before building a full React frontend.

---

## Deployment Architecture

### Local / Development

```mermaid
flowchart LR
    DEV[Developer Machine]
    subgraph Local Services
        APP[FastAPI App :8000]
        CACHE[(Local Cache)]
        LLM_API[Groq API]
    end
    DEV --> APP
    APP --> CACHE
    APP --> LLM_API
```

### Production (Suggested)

```mermaid
flowchart TB
    USER[User Browser] --> CDN[Static Frontend CDN]
    USER --> LB[Load Balancer]
    LB --> API1[API Instance 1]
    LB --> API2[API Instance 2]
    API1 --> CACHE[(Redis / File Cache)]
    API2 --> CACHE
    API1 --> LLM[Groq API]
    API2 --> LLM
```

| Concern | Approach |
|---------|----------|
| Dataset | Preprocessed at startup or baked into container image |
| Secrets | `GROQ_API_KEY` via environment variables |
| Frontend | Static build deployed to CDN or served by FastAPI |
| Scaling | Stateless API instances; shared cache for dataset |

---

## Error Handling & Resilience

| Failure Point | Strategy |
|---------------|----------|
| Dataset download fails | Retry with exponential backoff; serve from local cache if available |
| Zero filter matches | Return empty response with filter relaxation suggestions |
| Groq timeout | Retry once with `llama-3.1-8b-instant`; fallback to rule-based top-K by rating |
| Groq malformed JSON | Retry with stricter format instruction; fallback parser |
| Hallucinated restaurant | Drop entry via guard; log for monitoring |
| Invalid user input | Return 400 with field-level validation errors |

### Fallback Recommendation Mode

If Groq is unavailable, the system can degrade gracefully:

```
Return top 5 candidates sorted by rating (within budget)
with template-based explanations (no LLM required)
```

---

## Security Considerations

| Concern | Mitigation |
|---------|-----------|
| Groq API key exposure | Store `GROQ_API_KEY` in environment variables; never commit to source |
| Prompt injection via `additional` field | Sanitize free-text input; strip control characters |
| Rate limiting | Throttle API endpoints; respect Groq tier rate limits |
| Input validation | Strict schema validation on all user inputs |
| Data privacy | No user PII stored; preferences are ephemeral per request |

---

## Performance & Scalability

| Optimization | Impact |
|--------------|--------|
| Preprocess dataset at startup | Eliminates per-request parsing overhead |
| Cap candidates at 20–30 | Reduces LLM token usage by ~90% vs. full dataset |
| Cache preprocessed data locally | Faster cold starts |
| Async Groq calls | Non-blocking API during Groq inference |
| Index restaurants by location | O(1) lookup instead of full scan |

**Expected throughput (single instance):**

- Filtering: thousands of requests/sec (in-memory)
- Groq-bound: ~10–30 concurrent recommendation requests (Groq rate limits per tier)

---

## Observability

| Signal | What to Track |
|--------|--------------|
| Logs | Filter counts, Groq latency, parse failures, hallucination drops |
| Metrics | Request rate, p95 latency, empty-result rate, Groq token usage |
| Traces | End-to-end request span: filter → prompt → Groq → parse |

**Key dashboards:**

- Candidates per request (avg / p95)
- Groq success vs. fallback rate
- Empty result rate by location/cuisine

---

## Future Extensions

| Extension | Description |
|-----------|-------------|
| User accounts & history | Persist preferences and past recommendations |
| Semantic search | Embed restaurant descriptions for similarity matching |
| Multi-location support | Recommend across neighborhoods within a city |
| Feedback loop | Thumbs up/down to refine future rankings |
| RAG pipeline | Retrieve reviews/ambience data for richer explanations |
| Real-time data | Integrate live Zomato API instead of static dataset |
| A/B testing | Compare Groq models (e.g., 70B vs 8B) or prompt variants |

---

## Directory Structure (Suggested)

```
restaurant-recommender/
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI entry point
│   │   ├── orchestrator.py          # Pipeline coordinator
│   │   ├── models/
│   │   │   ├── preferences.py       # UserPreferences schema
│   │   │   └── recommendation.py    # Recommendation schema
│   │   ├── data/
│   │   │   ├── loader.py            # HuggingFace dataset loader
│   │   │   ├── preprocessor.py      # Clean & normalize
│   │   │   └── repository.py        # Query interface
│   │   ├── filters/
│   │   │   ├── pipeline.py          # Filter chain
│   │   │   ├── location.py
│   │   │   ├── budget.py
│   │   │   ├── cuisine.py
│   │   │   └── rating.py
│   │   ├── llm/
│   │   │   ├── groq_client.py       # Groq API client (LLMClient impl)
│   │   │   ├── prompt_builder.py    # Prompt templates
│   │   │   ├── response_parser.py   # JSON extraction
│   │   │   └── guard.py             # Anti-hallucination
│   │   └── api/
│   │       └── routes.py            # /recommend endpoint
│   ├── requirements.txt
│   └── .env.example                 # GROQ_API_KEY, GROQ_MODEL
├── frontend/
│   └── ...                          # React app (see Frontend Architecture)
├── data/
│   └── cache/                       # Preprocessed dataset cache
├── context.md
├── architecture.md
└── README.md
```

---

## Architecture Decision Records (ADRs)

### ADR-001: Filter Before LLM

**Decision:** Apply deterministic filters on structured data before invoking the LLM.  
**Rationale:** Reduces token cost, improves latency, and grounds recommendations in real data.  
**Alternatives rejected:** Sending full dataset to LLM; pure LLM-based retrieval.

### ADR-002: Structured JSON LLM Output

**Decision:** Require JSON-formatted LLM responses with a defined schema.  
**Rationale:** Enables reliable parsing and validation against the candidate set.  
**Alternatives rejected:** Free-form text parsing with regex.

### ADR-003: Hallucination Guard

**Decision:** Validate every LLM-returned restaurant name against the pre-filtered candidate set.  
**Rationale:** Ensures recommendations are grounded in the dataset (success criterion #2).  
**Alternatives rejected:** Trusting LLM output without verification.

### ADR-004: Groq as the LLM Provider

**Decision:** Use Groq as the sole LLM provider for ranking and explanation generation.  
**Rationale:** Groq delivers sub-second to low-second inference latency via LPU hardware, keeping the recommendation flow interactive while supporting capable open-weight models (e.g., Llama 3.3 70B) with JSON structured output.  
**Default model:** `llama-3.3-70b-versatile`  
**Alternatives rejected:** OpenAI, Anthropic (higher latency/cost for this use case), self-hosted models (operational overhead).

### ADR-005: LLM Client Interface

**Decision:** Wrap Groq calls behind a thin `LLMClient` interface.  
**Rationale:** Keeps orchestration and prompt logic independent of Groq SDK details; simplifies testing with mocks.  
**Alternatives rejected:** Calling the Groq SDK directly from every module.

---

## Summary

This architecture delivers a **Zomato-inspired AI recommendation system** by combining:

1. **Deterministic filtering** on real Hugging Face dataset records
2. **Groq-powered ranking and explanation** on a bounded candidate set
3. **Anti-hallucination validation** to keep recommendations trustworthy
4. **A clean layered design** separating data, filtering, intelligence, and presentation

The result is a system that meets all success criteria from `context.md`: personalized suggestions, grounded in real data, with human-like AI explanations, presented in a user-friendly format.
