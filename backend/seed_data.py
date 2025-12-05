import asyncio
import uuid
from datetime import datetime, timedelta
import random
from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv
from pathlib import Path

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
db_name = os.environ['DB_NAME']

# Sample data
DEPARTMENTS = ["SEO", "PPC", "Social Media", "Content Marketing", "Design", "Development", "Account Management", "Analytics"]

SAMPLE_EMPLOYEES = [
    {"name": "Ana García", "department": "SEO", "role": "SEO Specialist"},
    {"name": "Carlos López", "department": "PPC", "role": "PPC Manager"},
    {"name": "María Rodríguez", "department": "Social Media", "role": "Community Manager"},
    {"name": "José Martínez", "department": "Content Marketing", "role": "Content Writer"},
    {"name": "Laura Sánchez", "department": "Design", "role": "Graphic Designer"},
    {"name": "Pedro Gómez", "department": "Development", "role": "Frontend Developer"},
    {"name": "Carmen Torres", "department": "Account Management", "role": "Account Manager"},
    {"name": "Miguel Ruiz", "department": "Analytics", "role": "Data Analyst"},
    {"name": "Isabel Moreno", "department": "SEO", "role": "Technical SEO"},
    {"name": "Roberto Silva", "department": "PPC", "role": "Google Ads Specialist"},
    {"name": "Elena Jiménez", "department": "Social Media", "role": "Social Media Manager"},
    {"name": "Fernando Castro", "department": "Content Marketing", "role": "Content Strategist"},
    {"name": "Lucía Herrera", "department": "Design", "role": "UX Designer"},
    {"name": "Andrés Vega", "department": "Development", "role": "Backend Developer"},
    {"name": "Sofía Ramos", "department": "Account Management", "role": "Client Success Manager"},
]

SAMPLE_TASKS = [
    # SEO Tasks
    {"title": "Análisis de Keywords", "task_type": "Estratégico", "category": "Trabajo con Cliente", "estimated_hours": 3.0},
    {"title": "Optimización On-Page", "task_type": "Operativo", "category": "Trabajo con Cliente", "estimated_hours": 2.5},
    {"title": "Link Building", "task_type": "Operativo", "category": "Trabajo con Cliente", "estimated_hours": 4.0},
    {"title": "Auditoría Técnica SEO", "task_type": "Estratégico", "category": "Trabajo con Cliente", "estimated_hours": 5.0},
    
    # PPC Tasks
    {"title": "Configuración de Campañas", "task_type": "Estratégico", "category": "Trabajo con Cliente", "estimated_hours": 2.0},
    {"title": "Optimización de Pujas", "task_type": "Operativo", "category": "Trabajo con Cliente", "estimated_hours": 1.5},
    {"title": "Análisis de Performance", "task_type": "Operativo", "category": "Trabajo con Cliente", "estimated_hours": 2.0},
    {"title": "Creación de Anuncios", "task_type": "Operativo", "category": "Trabajo con Cliente", "estimated_hours": 3.0},
    
    # Social Media Tasks
    {"title": "Planificación de Contenido", "task_type": "Estratégico", "category": "Trabajo con Cliente", "estimated_hours": 4.0},
    {"title": "Creación de Posts", "task_type": "Operativo", "category": "Trabajo con Cliente", "estimated_hours": 2.0},
    {"title": "Community Management", "task_type": "Operativo", "category": "Trabajo con Cliente", "estimated_hours": 3.0},
    {"title": "Análisis de Métricas", "task_type": "Operativo", "category": "Trabajo con Cliente", "estimated_hours": 1.5},
    
    # Content Marketing Tasks
    {"title": "Estrategia de Contenidos", "task_type": "Estratégico", "category": "Trabajo con Cliente", "estimated_hours": 5.0},
    {"title": "Redacción de Artículos", "task_type": "Operativo", "category": "Trabajo con Cliente", "estimated_hours": 4.0},
    {"title": "Optimización SEO Content", "task_type": "Operativo", "category": "Trabajo con Cliente", "estimated_hours": 2.0},
    {"title": "Calendario Editorial", "task_type": "Estratégico", "category": "Planificación", "estimated_hours": 3.0},
    
    # Design Tasks
    {"title": "Diseño de Landing Pages", "task_type": "Operativo", "category": "Trabajo con Cliente", "estimated_hours": 6.0},
    {"title": "Creación de Creatividades", "task_type": "Operativo", "category": "Trabajo con Cliente", "estimated_hours": 4.0},
    {"title": "Wireframing", "task_type": "Estratégico", "category": "Planificación", "estimated_hours": 3.0},
    {"title": "Prototipado UX", "task_type": "Estratégico", "category": "Planificación", "estimated_hours": 5.0},
    
    # Development Tasks
    {"title": "Desarrollo Frontend", "task_type": "Operativo", "category": "Trabajo con Cliente", "estimated_hours": 8.0},
    {"title": "Implementación Backend", "task_type": "Operativo", "category": "Trabajo con Cliente", "estimated_hours": 6.0},
    {"title": "Testing y QA", "task_type": "Operativo", "category": "Proceso Interno", "estimated_hours": 3.0},
    {"title": "Deployment", "task_type": "Operativo", "category": "Proceso Interno", "estimated_hours": 2.0},
    
    # Account Management Tasks
    {"title": "Reuniones con Clientes", "task_type": "Estratégico", "category": "Reuniones", "estimated_hours": 2.0},
    {"title": "Propuestas Comerciales", "task_type": "Estratégico", "category": "Proceso Interno", "estimated_hours": 4.0},
    {"title": "Seguimiento de Proyectos", "task_type": "Administrativo", "category": "Proceso Interno", "estimated_hours": 2.0},
    {"title": "Reportes de Cliente", "task_type": "Administrativo", "category": "Trabajo con Cliente", "estimated_hours": 3.0},
    
    # Analytics Tasks
    {"title": "Setup Google Analytics", "task_type": "Operativo", "category": "Trabajo con Cliente", "estimated_hours": 2.0},
    {"title": "Creación de Dashboards", "task_type": "Operativo", "category": "Trabajo con Cliente", "estimated_hours": 4.0},
    {"title": "Análisis de Datos", "task_type": "Estratégico", "category": "Trabajo con Cliente", "estimated_hours": 6.0},
    {"title": "Reportes Mensuales", "task_type": "Administrativo", "category": "Trabajo con Cliente", "estimated_hours": 5.0},
    
    # General Tasks
    {"title": "Capacitación del Equipo", "task_type": "Estratégico", "category": "Aprendizaje", "estimated_hours": 4.0},
    {"title": "Documentación de Procesos", "task_type": "Administrativo", "category": "Proceso Interno", "estimated_hours": 3.0},
    {"title": "Reuniones de Equipo", "task_type": "Administrativo", "category": "Reuniones", "estimated_hours": 1.5},
    {"title": "Planning Semanal", "task_type": "Estratégico", "category": "Planificación", "estimated_hours": 2.0},
]

SAMPLE_SUGGESTIONS = [
    {
        "title": "Automatizar reportes semanales",
        "description": "Implementar un sistema que genere automáticamente los reportes semanales de performance, ahorrando tiempo manual en recopilación de datos.",
        "category": "Automatización",
        "potential_time_saving": 8.0
    },
    {
        "title": "Template library para Social Media",
        "description": "Crear una biblioteca de templates reutilizables para posts de redes sociales que acelere el proceso creativo.",
        "category": "Optimización",
        "potential_time_saving": 5.0
    },
    {
        "title": "Dashboard centralizado de métricas",
        "description": "Unificar todas las métricas de diferentes plataformas en un solo dashboard para facilitar el análisis.",
        "category": "Herramienta",
        "potential_time_saving": 10.0
    },
    {
        "title": "Proceso estandarizado de onboarding",
        "description": "Crear un proceso paso a paso para nuevos clientes que reduzca el tiempo de setup inicial.",
        "category": "Proceso",
        "potential_time_saving": 6.0
    },
    {
        "title": "Integración Slack-Trello",
        "description": "Conectar Slack con Trello para recibir notificaciones automáticas de cambios en proyectos.",
        "category": "Integración",
        "potential_time_saving": 3.0
    }
]

CLIENTS = ["TechStart", "EcoGreen", "FinanceMax", "HealthPlus", "RetailPro", "EduLearn", "FoodiePlace", "TravelGo"]
PROJECTS = ["Website Redesign", "SEO Campaign", "PPC Launch", "Content Strategy", "Social Media", "Brand Identity", "Analytics Setup", "Mobile App"]

async def seed_database():
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    print("🌱 Iniciando población de datos de ejemplo...")
    
    # Clear existing data
    await db.employees.delete_many({})
    await db.tasks.delete_many({})
    await db.time_entries.delete_many({})
    await db.suggestions.delete_many({})
    
    print("🗑️ Datos anteriores eliminados")
    
    # Insert employees
    employees = []
    for emp_data in SAMPLE_EMPLOYEES:
        employee = {
            "id": str(uuid.uuid4()),
            "name": emp_data["name"],
            "department": emp_data["department"],
            "role": emp_data["role"],
            "created_at": datetime.utcnow()
        }
        employees.append(employee)
    
    await db.employees.insert_many(employees)
    print(f"👥 {len(employees)} empleados creados")
    
    # Insert tasks
    tasks = []
    for task_data in SAMPLE_TASKS:
        task = {
            "id": str(uuid.uuid4()),
            "title": task_data["title"],
            "description": f"Descripción de la tarea: {task_data['title']}",
            "task_type": task_data["task_type"],
            "category": task_data["category"],
            "estimated_hours": task_data["estimated_hours"],
            "created_at": datetime.utcnow()
        }
        tasks.append(task)
    
    await db.tasks.insert_many(tasks)
    print(f"📋 {len(tasks)} tareas creadas")
    
    # Generate time entries for the last 30 days
    time_entries = []
    for day in range(30):  # Last 30 days
        date = datetime.utcnow() - timedelta(days=day)
        
        # Each day, 60-80% of employees log time
        active_employees = random.sample(employees, random.randint(int(len(employees)*0.6), int(len(employees)*0.8)))
        
        for employee in active_employees:
            # Each employee logs 2-4 tasks per day
            daily_tasks = random.sample(tasks, random.randint(2, 4))
            
            for task in daily_tasks:
                # Add some variation to the hours (80% to 120% of estimated)
                base_hours = task["estimated_hours"]
                actual_hours = base_hours * random.uniform(0.8, 1.2)
                
                time_entry = {
                    "id": str(uuid.uuid4()),
                    "employee_id": employee["id"],
                    "task_id": task["id"],
                    "hours_spent": round(actual_hours, 1),
                    "date": date,
                    "notes": f"Trabajo realizado en {task['title']}",
                    "client": random.choice(CLIENTS) if random.random() > 0.3 else None,
                    "project": random.choice(PROJECTS) if random.random() > 0.4 else None
                }
                time_entries.append(time_entry)
    
    await db.time_entries.insert_many(time_entries)
    print(f"⏰ {len(time_entries)} entradas de tiempo creadas")
    
    # Insert suggestions
    suggestions = []
    for i, sug_data in enumerate(SAMPLE_SUGGESTIONS):
        suggestion = {
            "id": str(uuid.uuid4()),
            "title": sug_data["title"],
            "description": sug_data["description"],
            "suggested_by": random.choice(employees)["id"],
            "category": sug_data["category"],
            "potential_time_saving": sug_data["potential_time_saving"],
            "status": "Pendiente",
            "votes": random.randint(1, 15),
            "created_at": datetime.utcnow() - timedelta(days=random.randint(1, 10))
        }
        suggestions.append(suggestion)
    
    await db.suggestions.insert_many(suggestions)
    print(f"💡 {len(suggestions)} sugerencias creadas")
    
    print("✅ ¡Base de datos poblada exitosamente!")
    print(f"📊 Datos creados:")
    print(f"   - {len(employees)} empleados")
    print(f"   - {len(tasks)} tareas")
    print(f"   - {len(time_entries)} entradas de tiempo")
    print(f"   - {len(suggestions)} sugerencias")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(seed_database())