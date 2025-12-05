from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timedelta
from enum import Enum

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI(title="Dashboard de Productividad Colaborativa")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Enums
class DepartmentType(str, Enum):
    SEO = "SEO"
    PPC = "PPC"
    SOCIAL_MEDIA = "Social Media"
    CONTENT = "Content Marketing"
    DESIGN = "Design"
    DEVELOPMENT = "Development"
    ACCOUNT_MANAGEMENT = "Account Management"
    ANALYTICS = "Analytics"

class TaskType(str, Enum):
    STRATEGIC = "Estratégico"
    OPERATIONAL = "Operativo"
    ADMINISTRATIVE = "Administrativo"

class ActivityCategory(str, Enum):
    CLIENT_WORK = "Trabajo con Cliente"
    INTERNAL_PROCESS = "Proceso Interno"
    LEARNING = "Aprendizaje"
    MEETING = "Reuniones"
    PLANNING = "Planificación"

# Models
class Employee(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    department: DepartmentType
    role: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

class EmployeeCreate(BaseModel):
    name: str
    department: DepartmentType
    role: str

class Task(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    description: Optional[str] = None
    task_type: TaskType
    category: ActivityCategory
    estimated_hours: Optional[float] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    task_type: TaskType
    category: ActivityCategory
    estimated_hours: Optional[float] = None

class TimeEntry(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    employee_id: str
    task_id: str
    hours_spent: float
    date: datetime = Field(default_factory=datetime.utcnow)
    notes: Optional[str] = None
    client: Optional[str] = None
    project: Optional[str] = None

class TimeEntryCreate(BaseModel):
    employee_id: str
    task_id: str
    hours_spent: float
    notes: Optional[str] = None
    client: Optional[str] = None
    project: Optional[str] = None

class ProcessSuggestion(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    description: str
    suggested_by: str  # employee_id, pero será anónimo en el frontend
    category: str
    potential_time_saving: Optional[float] = None
    status: str = "Pendiente"  # Pendiente, En Revisión, Implementada, Rechazada
    votes: int = 0
    created_at: datetime = Field(default_factory=datetime.utcnow)

class ProcessSuggestionCreate(BaseModel):
    title: str
    description: str
    suggested_by: str
    category: str
    potential_time_saving: Optional[float] = None

# API Routes

# Employees
@api_router.post("/employees", response_model=Employee)
async def create_employee(employee: EmployeeCreate):
    employee_dict = employee.dict()
    employee_obj = Employee(**employee_dict)
    await db.employees.insert_one(employee_obj.dict())
    return employee_obj

@api_router.get("/employees", response_model=List[Employee])
async def get_employees():
    employees = await db.employees.find().to_list(1000)
    return [Employee(**emp) for emp in employees]

@api_router.get("/employees/{employee_id}", response_model=Employee)
async def get_employee(employee_id: str):
    employee = await db.employees.find_one({"id": employee_id})
    if not employee:
        raise HTTPException(status_code=404, detail="Empleado no encontrado")
    return Employee(**employee)

# Tasks
@api_router.post("/tasks", response_model=Task)
async def create_task(task: TaskCreate):
    task_dict = task.dict()
    task_obj = Task(**task_dict)
    await db.tasks.insert_one(task_obj.dict())
    return task_obj

@api_router.get("/tasks", response_model=List[Task])
async def get_tasks():
    tasks = await db.tasks.find().to_list(1000)
    return [Task(**task) for task in tasks]

# Time Entries
@api_router.post("/time-entries", response_model=TimeEntry)
async def create_time_entry(time_entry: TimeEntryCreate):
    # Verificar que el empleado y la tarea existan
    employee = await db.employees.find_one({"id": time_entry.employee_id})
    if not employee:
        raise HTTPException(status_code=404, detail="Empleado no encontrado")
    
    task = await db.tasks.find_one({"id": time_entry.task_id})
    if not task:
        raise HTTPException(status_code=404, detail="Tarea no encontrada")
    
    time_entry_dict = time_entry.dict()
    time_entry_obj = TimeEntry(**time_entry_dict)
    await db.time_entries.insert_one(time_entry_obj.dict())
    return time_entry_obj

@api_router.get("/time-entries", response_model=List[TimeEntry])
async def get_time_entries():
    time_entries = await db.time_entries.find().to_list(1000)
    return [TimeEntry(**entry) for entry in time_entries]

# Process Suggestions
@api_router.post("/suggestions", response_model=ProcessSuggestion)
async def create_suggestion(suggestion: ProcessSuggestionCreate):
    suggestion_dict = suggestion.dict()
    suggestion_obj = ProcessSuggestion(**suggestion_dict)
    await db.suggestions.insert_one(suggestion_obj.dict())
    return suggestion_obj

@api_router.get("/suggestions", response_model=List[ProcessSuggestion])
async def get_suggestions():
    suggestions = await db.suggestions.find().sort("votes", -1).to_list(1000)
    return [ProcessSuggestion(**sug) for sug in suggestions]

@api_router.post("/suggestions/{suggestion_id}/vote")
async def vote_suggestion(suggestion_id: str):
    result = await db.suggestions.update_one(
        {"id": suggestion_id},
        {"$inc": {"votes": 1}}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Sugerencia no encontrada")
    return {"message": "Voto registrado"}

# Dashboard Analytics
@api_router.get("/dashboard/company-health")
async def get_company_health():
    # Agregación de datos para el dashboard principal
    pipeline_time_distribution = [
        {
            "$lookup": {
                "from": "tasks",
                "localField": "task_id",
                "foreignField": "id",
                "as": "task_info"
            }
        },
        {"$unwind": "$task_info"},
        {
            "$group": {
                "_id": "$task_info.task_type",
                "total_hours": {"$sum": "$hours_spent"},
                "count": {"$sum": 1}
            }
        }
    ]
    
    time_distribution = await db.time_entries.aggregate(pipeline_time_distribution).to_list(100)
    
    # Distribución por departamento
    pipeline_dept_distribution = [
        {
            "$lookup": {
                "from": "employees",
                "localField": "employee_id",
                "foreignField": "id",
                "as": "employee_info"
            }
        },
        {"$unwind": "$employee_info"},
        {
            "$group": {
                "_id": "$employee_info.department",
                "total_hours": {"$sum": "$hours_spent"},
                "count": {"$sum": 1}
            }
        }
    ]
    
    dept_distribution = await db.time_entries.aggregate(pipeline_dept_distribution).to_list(100)
    
    # Actividades más comunes
    pipeline_activities = [
        {
            "$lookup": {
                "from": "tasks",
                "localField": "task_id",
                "foreignField": "id",
                "as": "task_info"
            }
        },
        {"$unwind": "$task_info"},
        {
            "$group": {
                "_id": "$task_info.category",
                "total_hours": {"$sum": "$hours_spent"},
                "avg_hours": {"$avg": "$hours_spent"}
            }
        },
        {"$sort": {"total_hours": -1}}
    ]
    
    activities = await db.time_entries.aggregate(pipeline_activities).to_list(100)
    
    return {
        "time_distribution": time_distribution,
        "department_distribution": dept_distribution,
        "top_activities": activities,
        "total_employees": await db.employees.count_documents({}),
        "total_suggestions": await db.suggestions.count_documents({}),
        "pending_suggestions": await db.suggestions.count_documents({"status": "Pendiente"})
    }

@api_router.get("/dashboard/department/{department}")
async def get_department_metrics(department: str):
    # Métricas específicas por departamento
    pipeline = [
        {
            "$lookup": {
                "from": "employees",
                "localField": "employee_id",
                "foreignField": "id",
                "as": "employee_info"
            }
        },
        {"$unwind": "$employee_info"},
        {"$match": {"employee_info.department": department}},
        {
            "$lookup": {
                "from": "tasks",
                "localField": "task_id",
                "foreignField": "id",
                "as": "task_info"
            }
        },
        {"$unwind": "$task_info"},
        {
            "$group": {
                "_id": "$task_info.category",
                "total_hours": {"$sum": "$hours_spent"},
                "avg_hours": {"$avg": "$hours_spent"},
                "count": {"$sum": 1}
            }
        }
    ]
    
    dept_data = await db.time_entries.aggregate(pipeline).to_list(100)
    
    return {
        "department": department,
        "activities": dept_data,
        "total_employees": await db.employees.count_documents({"department": department})
    }

@api_router.get("/dashboard/process-optimization")
async def get_process_optimization():
    # Identificar procesos que consumen más tiempo del estimado
    pipeline = [
        {
            "$lookup": {
                "from": "tasks",
                "localField": "task_id",
                "foreignField": "id",
                "as": "task_info"
            }
        },
        {"$unwind": "$task_info"},
        {"$match": {"task_info.estimated_hours": {"$exists": True, "$ne": None}}},
        {
            "$group": {
                "_id": "$task_info.title",
                "total_actual_hours": {"$sum": "$hours_spent"},
                "estimated_hours": {"$first": "$task_info.estimated_hours"},
                "category": {"$first": "$task_info.category"},
                "count": {"$sum": 1}
            }
        },
        {
            "$addFields": {
                "efficiency_ratio": {"$divide": ["$total_actual_hours", "$estimated_hours"]},
                "avg_actual_hours": {"$divide": ["$total_actual_hours", "$count"]}
            }
        },
        {"$match": {"efficiency_ratio": {"$gt": 1.2}}},  # Procesos que toman 20% más tiempo
        {"$sort": {"efficiency_ratio": -1}}
    ]
    
    inefficient_processes = await db.time_entries.aggregate(pipeline).to_list(100)
    
    return {
        "inefficient_processes": inefficient_processes,
        "optimization_opportunities": len(inefficient_processes)
    }

# Health check
@api_router.get("/")
async def root():
    return {"message": "Dashboard de Productividad Colaborativa API"}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()