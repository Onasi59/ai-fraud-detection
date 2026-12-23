# AI Fraud Detection System

A full-stack dashboard for analysing transaction fraud risk with a trained machine-learning model.

## Features

- Analyse individual transactions and view fraud probability, prediction, and risk level.
- Upload CSV or Excel (`.xlsx`) files with up to 500 transactions.
- Download batch-analysis results as CSV.
- View transaction history, search by customer, filter by risk, sort results, and export the visible history to CSV.
- View dashboard statistics and risk distribution.

## Technology

- Frontend: React, TypeScript, Vite, Tailwind CSS
- Backend: FastAPI, SQLAlchemy, scikit-learn
- Database: PostgreSQL

## Run locally

Start PostgreSQL, then use two terminals.

```bash
# Terminal 1 - backend
cd backend
source venv/bin/activate
uvicorn main:app --reload
```

```bash
# Terminal 2 - frontend
cd frontend
npm install
npm run dev
```

Open the frontend address printed by Vite, normally `http://localhost:5173`.

## Batch file columns

The CSV or Excel upload needs these columns:

```text
customer_id, amount, channel, merchant_category, bank, location, age_group, timestamp
```

## Deploy with Render

This repository includes `render.yaml`, which creates a Render PostgreSQL database, FastAPI API service, and React static site. In Render, choose **New > Blueprint**, connect this GitHub repository, and deploy from the `main` branch.
