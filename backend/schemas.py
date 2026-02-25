from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

class City(BaseModel):
    x: float
    y: float

class ProblemBase(BaseModel):
    name: str
    cities: List[List[float]]

class ProblemCreate(ProblemBase):
    pass

class Problem(ProblemBase):
    id: int
    created_at: datetime

    class Config:
        orm_mode = True
        from_attributes = True

class RunCreate(BaseModel):
    problem_id: int
    algorithm_type: str # 'SA' or 'QIA'
    params: Optional[Dict[str, Any]] = {}

class IterationBase(BaseModel):
    iteration_num: int
    distance: float
    path: List[int]

class Run(BaseModel):
    id: int
    problem_id: int
    algorithm_type: str
    params: Dict[str, Any]
    best_distance: Optional[float]
    best_path: Optional[List[int]]
    created_at: datetime

    class Config:
        orm_mode = True
        from_attributes = True
