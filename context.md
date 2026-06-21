# Project Context: AI-Powered Restaurant Recommendation System

## Overview

Build an AI-powered restaurant recommendation service inspired by **Zomato**. The system intelligently suggests restaurants based on user preferences by combining structured data with a **Large Language Model (LLM)**.

---

## Objective

Design and implement an application that:

- Takes user preferences (such as location, budget, cuisine, and ratings)
- Uses a real-world dataset of restaurants
- Leverages an LLM to generate personalized, human-like recommendations
- Displays clear and useful results to the user

---

## System Workflow

### 1. Data Ingestion

- Load and preprocess the Zomato dataset from Hugging Face
- **Dataset URL:** https://huggingface.co/datasets/ManikaSaini/zomato-restaurant-recommendation
- Extract relevant fields such as:
  - Restaurant name
  - Location
  - Cuisine
  - Cost
  - Rating
  - (and other applicable fields)

### 2. User Input

Collect user preferences:

| Preference | Examples |
|------------|----------|
| Location | Delhi, Bangalore |
| Budget | low, medium, high |
| Cuisine | Italian, Chinese |
| Minimum rating | Numeric threshold |
| Additional preferences | family-friendly, quick service, etc. |

### 3. Integration Layer

- Filter and prepare relevant restaurant data based on user input
- Pass structured results into an LLM prompt
- Design a prompt that helps the LLM reason and rank options

### 4. Recommendation Engine

Use the LLM to:

- Rank restaurants
- Provide explanations (why each recommendation fits)
- Optionally summarize choices

### 5. Output Display

Present top recommendations in a user-friendly format:

- Restaurant Name
- Cuisine
- Rating
- Estimated Cost
- AI-generated explanation

---

## Key Components Summary

| Component | Responsibility |
|-----------|----------------|
| Data layer | Load, clean, and query Zomato dataset |
| Input layer | Capture and validate user preferences |
| Filter layer | Narrow candidates by location, budget, cuisine, rating |
| LLM layer | Rank, explain, and optionally summarize recommendations |
| UI layer | Display structured results with AI explanations |

---

## Data Source

- **Platform:** Hugging Face
- **Dataset:** `ManikaSaini/zomato-restaurant-recommendation`
- **Link:** https://huggingface.co/datasets/ManikaSaini/zomato-restaurant-recommendation

---

## User Preference Schema

```
location: string          # e.g., "Delhi", "Bangalore"
budget: enum              # "low" | "medium" | "high"
cuisine: string           # e.g., "Italian", "Chinese"
min_rating: number       # minimum acceptable rating
additional: string[]      # e.g., ["family-friendly", "quick service"]
```

---

## Expected Output Schema

Each recommendation should include:

```
restaurant_name: string
cuisine: string
rating: number
estimated_cost: string | number
explanation: string      # AI-generated reasoning
```

---

## Technical Considerations

- **Structured filtering first:** Apply deterministic filters on dataset before LLM invocation to reduce token usage and improve relevance.
- **Prompt design:** The LLM prompt should receive filtered restaurant records and user preferences, and instruct the model to rank and explain choices.
- **Human-like output:** Recommendations should read naturally, not as raw data dumps.
- **Scalability:** Filtering before LLM calls keeps latency and cost manageable.

---

## Success Criteria

1. User can specify preferences and receive tailored restaurant suggestions.
2. Recommendations are grounded in real dataset entries (not hallucinated restaurants).
3. Each suggestion includes a clear AI-generated explanation.
4. Results are presented in a readable, user-friendly format.
