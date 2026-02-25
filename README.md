# Quantum-Inspired Algorithms for Optimization

This project is a full-stack web application designed to solve the **Traveling Salesman Problem (TSP)** using **Quantum-Inspired Optimization Algorithms** and compare their performance against classical **Simulated Annealing**.

It features a robust backend built with **FastAPI** to handle the algorithm processing logic, a **React/Vite** frontend for visualizing paths and optimization progress, and a **PostgreSQL** database running in Docker to persist data such as iterations, algorithms' parameters, and generated paths.

## Key Features

- **Quantum-Inspired Algorithm:** Utilizes principles of quantum mechanics (tunneling, amplitude amplification) to optimize routing problems.
- **Classical Comparison:** Run traditional Simulated Annealing algorithms against the quantum-inspired ones to see performance differences.
- **Real-Time Visualization:** Using React, Recharts, and Framer Motion, the frontend dynamically maps out algorithmic solutions and problem paths (such as geometric circles, clusters, grids).
- **Persistent Data:** Both algorithm runs and iterations are securely stored in a PostgreSQL database for historical comparisons.

## Tech Stack

### Backend
- **Python 3.x**
- **FastAPI** & **Uvicorn** (Web Framework & Server)
- **SQLAlchemy** & **psycopg2** (ORM & Database adapter)
- **NumPy** & **SciPy** (Mathematical and scientific functions)
- **Pydantic** (Data validation)

### Frontend
- **React 19** & **Vite**
- **Axios** (Data fetching)
- **Recharts** (Data visualization)
- **Framer Motion** (Animations)
- **Lucide-React** (Icons)

### Database
- **PostgreSQL 15** (via Docker Compose)

## Prerequisites

- **Node.js & npm**
- **Python 3.9+** (and a virtual environment utility)
- **Docker** and **Docker Compose** (for PostgreSQL)

## Setup & Installation

### 1. Database Configuration
Make sure Docker is running on your machine. Start the PostgreSQL container:
```bash
docker-compose up -d
```

### 2. Environment Variables
Add your `.env` file in the `backend/` directory with necessary API keys if desired (e.g., `OPENROUTER_API_KEY`, `GEMINI_API_KEY`).

### 3. Install All Dependencies
We utilize a single script to install node modules and python dependencies using a virtual environment (`backend/venv`).

From the root directory, run:
```bash
npm run install-all
```
*(Note: The root `package.json` assumes the Python virtual environment is located at `backend/venv/Scripts/pip.exe`. Adjust according to your operating system if needed.)*

## Running the Application

To start both the FastAPI backend and the Vite frontend concurrently, simply run:

```bash
npm run dev
```

Alternatively, you can run them separately:
- **Backend:** `npm run backend`
- **Frontend:** `cd frontend && npm run dev`

## API Endpoints

- `GET /` - Healthcheck
- `POST /problems` - Create a new TSP problem (list of cities)
- `POST /problems/seed` - Populate test TSP problems (e.g., Geometric Circle, Urban Grid)
- `POST /runs` - Start an optimization job using `SA` or `QuantumInspired`
- `GET /runs/{run_id}/iterations` - Fetch background iteration data for live updating visuals

## Project Structure

```text
├── backend/
│   ├── core/             # Configuration parsing & settings
│   ├── solvers/          # Optimization Solvers (Quantum Inspired & SA)
│   ├── main.py           # FastAPI application entry point
│   ├── models.py         # SQLAlchemy Database models
│   ├── schemas.py        # Pydantic validation schemas
│   ├── database.py       # Database engine and session setup
│   └── requirements.txt
├── frontend/
│   ├── src/              # React application source code
│   ├── index.html
│   ├── vite.config.js
│   └── package.json    
├── docker-compose.yml    # Startup routine for Postgres DB
└── package.json          # Root scripts utilizing concurrently
```
