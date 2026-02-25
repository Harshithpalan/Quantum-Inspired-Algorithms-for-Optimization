from sqlalchemy import Column, Integer, String, JSON, Float, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from .database import Base
import datetime

class Problem(Base):
    __tablename__ = "problems"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    cities = Column(JSON) # List of [x, y] coordinates
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    runs = relationship("Run", back_populates="problem")

class Run(Base):
    __tablename__ = "runs"

    id = Column(Integer, primary_key=True, index=True)
    problem_id = Column(Integer, ForeignKey("problems.id"))
    algorithm_type = Column(String) # 'SA' or 'QIA'
    params = Column(JSON)
    best_distance = Column(Float)
    best_path = Column(JSON)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    problem = relationship("Problem", back_populates="runs")
    iterations = relationship("Iteration", back_populates="run")

class Iteration(Base):
    __tablename__ = "iterations"

    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(Integer, ForeignKey("runs.id"))
    iteration_num = Column(Integer)
    distance = Column(Float)
    path = Column(JSON)

    run = relationship("Run", back_populates="iterations")
