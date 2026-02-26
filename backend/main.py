import os
import sys
from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
import json

# Ensure the root project directory is in sys.path for absolute imports on Vercel
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from backend.core.config import settings
from backend import models, schemas, database
from backend.solvers.simulated_annealing import SimulatedAnnealingSolver
from backend.solvers.quantum_inspired import QuantumInspiredSolver

try:
    models.Base.metadata.create_all(bind=database.engine)
except Exception as e:
    print(f"Metadata creation failed (expected on some serverless platforms): {e}")

app = FastAPI(title="Quantum-Inspired TSP Solver API")

# Define the router
router = APIRouter()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@router.get("/")
async def root():
    return {
        "status": "ok", 
        "message": "Quantum-Inspired TSP Solver API is running",
        "keys_loaded": {
            "openrouter": bool(settings.OPENROUTER_API_KEY),
            "gemini": bool(settings.GEMINI_API_KEY)
        }
    }

@router.post("/problems", response_model=schemas.Problem)
def create_problem(problem: schemas.ProblemCreate, db: Session = Depends(database.get_db)):
    db_problem = models.Problem(name=problem.name, cities=problem.cities)
    db.add(db_problem)
    db.commit()
    db.refresh(db_problem)
    return db_problem

@router.post("/problems/seed", response_model=List[schemas.Problem])
def seed_problems(db: Session = Depends(database.get_db)):
    import random
    import math
    
    seeds = []
    
    # 1. Geometric Circle
    circle_cities = []
    for i in range(12):
        angle = (2 * math.pi * i) / 12
        circle_cities.append([400 + 200 * math.cos(angle), 250 + 200 * math.sin(angle)])
    seeds.append({"name": "Geometric Circle", "cities": circle_cities})
    
    # 2. Clustered Cities
    clustered_cities = []
    centers = [[200, 150], [600, 150], [400, 400]]
    for center in centers:
        for _ in range(4):
            clustered_cities.append([center[0] + random.uniform(-50, 50), center[1] + random.uniform(-50, 50)])
    seeds.append({"name": "Industrial Clusters", "cities": clustered_cities})
    
    # 3. Grid Layout
    grid_cities = []
    for x in range(200, 700, 150):
        for y in range(100, 500, 150):
            grid_cities.append([float(x), float(y)])
    seeds.append({"name": "Urban Grid", "cities": grid_cities})

    created_problems = []
    for seed in seeds:
        db_p = db.query(models.Problem).filter(models.Problem.name == seed["name"]).first()
        if not db_p:
            db_p = models.Problem(name=seed["name"], cities=seed["cities"])
            db.add(db_p)
            db.commit()
            db.refresh(db_p)
        created_problems.append(db_p)
        
    return created_problems

@router.get("/problems", response_model=List[schemas.Problem])
def get_problems(db: Session = Depends(database.get_db)):
    return db.query(models.Problem).all()

@router.get("/problems/{problem_id}", response_model=schemas.Problem)
def get_problem(problem_id: int, db: Session = Depends(database.get_db)):
    p = db.query(models.Problem).filter(models.Problem.id == problem_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Problem not found")
    return p

def run_solver_task(run_id: int, problem_id: int, algorithm: str, params: dict):
    db = next(database.get_db())
    problem = db.query(models.Problem).filter(models.Problem.id == problem_id).first()
    if not problem:
        return

    if algorithm == "SA":
        solver = SimulatedAnnealingSolver(
            problem.cities, 
            initial_temp=params.get("initial_temp", 100.0),
            cooling_rate=params.get("cooling_rate", 0.995),
            max_iter=params.get("max_iter", 1000)
        )
    else:
        solver = QuantumInspiredSolver(
            problem.cities,
            max_iter=params.get("max_iter", 1000),
            tunneling_prob=params.get("tunneling_prob", 0.1),
            beta=params.get("beta", 1.0)
        )

    def save_iteration(i, dist, path):
        # We save every 50 iterations to avoid DB bloat in this demo
        if i % 50 == 0:
            iteration = models.Iteration(run_id=run_id, iteration_num=i, distance=dist, path=path)
            db.add(iteration)
            db.commit()

    best_path, best_dist, history = solver.solve(callback=save_iteration)
    
    # Save final result
    run = db.query(models.Run).filter(models.Run.id == run_id).first()
    run.best_distance = best_dist
    run.best_path = best_path
    db.commit()
    db.close()

@router.post("/runs", response_model=schemas.Run)
def start_run(run: schemas.RunCreate, background_tasks: BackgroundTasks, db: Session = Depends(database.get_db)):
    db_run = models.Run(
        problem_id=run.problem_id,
        algorithm_type=run.algorithm_type,
        params=run.params
    )
    db.add(db_run)
    db.commit()
    db.refresh(db_run)
    
    background_tasks.add_task(run_solver_task, db_run.id, run.problem_id, run.algorithm_type, run.params)
    
    return db_run

@router.get("/runs/{run_id}", response_model=schemas.Run)
def get_run(run_id: int, db: Session = Depends(database.get_db)):
    r = db.query(models.Run).filter(models.Run.id == run_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Run not found")
    return r

@router.get("/runs/{run_id}/iterations", response_model=List[schemas.IterationBase])
def get_run_iterations(run_id: int, db: Session = Depends(database.get_db)):
    return db.query(models.Iteration).filter(models.Iteration.run_id == run_id).order_by(models.Iteration.iteration_num).all()

# Include the router twice: once with prefix (for Vercel) and once without (for local dev)
app.include_router(router, prefix="/api")
app.include_router(router)
