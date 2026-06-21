# Deployment Plan

This document outlines the steps to deploy the Restaurant Recommender project, with the backend hosted on Railway and the frontend hosted on Vercel.

## Pre-Requisites
1. Your code must be pushed to GitHub: [https://github.com/createwithsayli/Zomatoproject.git](https://github.com/createwithsayli/Zomatoproject.git)
2. You need an account on [Railway](https://railway.app/).
3. You need an account on [Vercel](https://vercel.com/).

---

## Part 1: Backend Deployment (Railway)

We deploy the backend first so we can get the API URL required by the frontend.

1. **Log into Railway** and click **New Project**.
2. Select **Deploy from GitHub repo** and choose your `Zomatoproject` repository.
3. Railway will start building. Since this is a monorepo, we need to specify that the backend is in the `/backend` folder.
4. **Configure Root Directory**:
   - Go to your new service's **Settings** tab.
   - Under **Build**, find **Root Directory** and type `/backend`.
   - Railway should automatically detect it as a Python app.
5. **Set Environment Variables**:
   - Go to the **Variables** tab.
   - Add your environment variables exactly as they are in your `.env` file:
     - `GROQ_API_KEY`: *(your actual API key)*
     - `GROQ_MODEL`: `llama-3.3-70b-versatile`
     - `GROQ_FALLBACK_MODEL`: `llama-3.1-8b-instant`
6. **Generate a Domain**:
   - Go back to the **Settings** tab.
   - Under **Environment**, click **Generate Domain**.
   - Copy this new domain (e.g., `https://zomatoproject-production.up.railway.app`). **You will need this for Vercel.**

*(Note: The backend CORS settings have already been updated to allow requests from any origin `["*"]`, so it will accept requests from Vercel).*

---

## Part 2: Frontend Deployment (Vercel)

Now we deploy the frontend and connect it to the Railway backend.

1. **Log into Vercel** and click **Add New... > Project**.
2. **Import your GitHub Repository** (`Zomatoproject`).
3. **Configure the Project**:
   - Under **Root Directory**, click "Edit" and select the `frontend` folder.
   - Vercel will automatically detect that this is a Vite project and set the correct build commands (`npm run build`).
4. **Set Environment Variables**:
   - Expand the **Environment Variables** section.
   - Add a new variable:
     - **Name**: `VITE_API_URL`
     - **Value**: *(Paste the Railway domain you copied in Part 1, making sure there is NO trailing slash at the end)*
5. Click **Deploy**.

---

## Part 3: Verification

1. Wait for Vercel to finish building and deploying.
2. Click the domain provided by Vercel to open your live application.
3. Test out the app by selecting preferences and generating recommendations. It should successfully talk to your Railway backend and generate results using Groq!
