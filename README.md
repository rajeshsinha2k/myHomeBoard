# myHomeBoard

A local-first household and shared-space logistics web application built for everyday multi-generational living (ages 10 to 65).

## Why I Built This
In a busy shared household, everyday coordination often breaks down over small, preventable friction: duplicate grocery runs, forgotten home maintenance, uneven chore loads, and mobile apps that require constant internet, cloud accounts, or interfaces that are frustrating for older family members.

`myHomeBoard` runs locally in any browser over home Wi-Fi using Python and TypeScript—requiring zero cloud subscriptions, zero external accounts, and zero internet dependency.

## Architecture Overview
- **Backend:** Python 3.12, FastAPI, SQLAlchemy, SQLite3 (local-first storage)
- **Frontend:** TypeScript, React, Vite, HTML5 SVG/Canvas
- **Core Capabilities (In Progress):**
  - Interactive spatial room and storage zone mapping
  - Shared household inventory with low-stock and expiration tracking
  - Fairness-weighted chore rotation and recurring maintenance scheduler
  - Offline-first delta sync and conflict resolution
  - Adaptive multi-generational UI modes (Standard Board & High-Clarity Large-Type Mode)

## Quick Start (Local Development)

1. Backend:
   cd backend
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   uvicorn app.main:app --reload --port 8000

2. Frontend:
   cd frontend
   npm install
   npm run dev
