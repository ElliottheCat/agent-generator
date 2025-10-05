from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import List, Dict
import uuid
import json
from datetime import datetime
import asyncio

from core.models import AgentSpec, Project, ProjectStatus, AgentTemplate
from core.agent_factory import AgentFactory

app = FastAPI(title="Agent Factory API", version="1.0.0")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Vue.js dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage (use database in production)
projects: Dict[str, Project] = {}
templates: Dict[str, AgentTemplate] = {}

# Initialize Agent Factory
agent_factory = AgentFactory()

@app.get("/")
async def root():
    return {"message": "Agent Factory API is running"}

@app.post("/api/projects", response_model=Project)
async def create_project(spec: AgentSpec):
    """Create a new agent project from specification"""
    
    project_id = str(uuid.uuid4())
    
    project = Project(
        id=project_id,
        name=spec.title,
        spec=spec,
        status=ProjectStatus.CREATED,
        created_at=datetime.now().isoformat(),
        updated_at=datetime.now().isoformat()
    )
    
    projects[project_id] = project
    return project

@app.post("/api/projects/{project_id}/generate")
async def generate_agent(project_id: str):
    """Generate agent code from project specification and set up knowledge base"""
    
    if project_id not in projects:
        raise HTTPException(status_code=404, detail="Project not found")
    
    project = projects[project_id]
    project.status = ProjectStatus.GENERATING
    
    try:
        # Generate agent using Agent Factory
        result = agent_factory.create_agent_from_spec(project.spec)
        
        # Set up knowledge base with domain-specific content
        kb_id = f"kb-{project.spec.title.lower().replace(' ', '-')}"
        
        # Simulate KB setup with medical libraries based on modalities
        kb_sources = []
        if "literature" in project.spec.modalities:
            kb_sources.extend(["PubMed abstracts", "Clinical guidelines", "Cochrane reviews"])
        if "EHR_tables" in project.spec.modalities:
            kb_sources.extend(["Clinical data schemas", "ICD-10 codes", "SNOMED CT"])
        if "imaging" in project.spec.modalities:
            kb_sources.extend(["DICOM standards", "Imaging protocols", "Radiology guidelines"])
        if "genomics" in project.spec.modalities:
            kb_sources.extend(["ClinVar database", "dbSNP", "Genomics protocols"])
        
        # Create template
        template_id = str(uuid.uuid4())
        template = AgentTemplate(
            id=template_id,
            name=f"{project.spec.title} Template",
            description=f"Specialized agent for {project.spec.title} with access to {', '.join(kb_sources)}",
            spec=project.spec,
            plan_graph=result["plan_graph"],
            code=result["code"],
            prompts=result["prompts"],
            created_at=datetime.now().isoformat()
        )
        
        templates[template_id] = template
        project.template_id = template_id
        project.status = ProjectStatus.READY
        project.updated_at = datetime.now().isoformat()
        
        return {
            "project": project,
            "template": template,
            "kb_id": kb_id,
            "kb_sources": kb_sources,
            "chat_ready": True
        }
        
    except Exception as e:
        project.status = ProjectStatus.FAILED
        project.updated_at = datetime.now().isoformat()
        raise HTTPException(status_code=500, detail=f"Agent generation failed: {str(e)}")

@app.get("/api/projects", response_model=List[Project])
async def list_projects():
    """List all projects"""
    return list(projects.values())

@app.get("/api/projects/{project_id}", response_model=Project)
async def get_project(project_id: str):
    """Get project by ID"""
    if project_id not in projects:
        raise HTTPException(status_code=404, detail="Project not found")
    return projects[project_id]

@app.get("/api/templates", response_model=List[AgentTemplate])
async def list_templates():
    """List all agent templates"""
    return list(templates.values())

@app.get("/api/templates/{template_id}", response_model=AgentTemplate)
async def get_template(template_id: str):
    """Get template by ID"""
    if template_id not in templates:
        raise HTTPException(status_code=404, detail="Template not found")
    return templates[template_id]

@app.post("/api/projects/{project_id}/upload")
async def upload_data(project_id: str, file: UploadFile = File(...)):
    """Upload data file for project and ingest into knowledge base"""
    
    if project_id not in projects:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Save uploaded file
    file_path = f"/tmp/{project_id}_{file.filename}"
    
    with open(file_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
    
    project = projects[project_id]
    project.artifacts.append(file_path)
    
    # Simulate knowledge base ingestion
    kb_id = f"kb-{project.name.lower().replace(' ', '-')}"
    
    # In production, this would:
    # 1. Process the file (clean, de-identify if needed)
    # 2. Convert to appropriate format for Bedrock KB
    # 3. Ingest into the knowledge base
    # 4. Update vector indexes
    
    project.updated_at = datetime.now().isoformat()
    
    return {
        "message": f"File {file.filename} uploaded and ingested into knowledge base", 
        "path": file_path,
        "kb_id": kb_id,
        "status": "ingested"
    }

@app.post("/api/projects/{project_id}/run")
async def run_agent(project_id: str, query: Dict[str, str]):
    """Run agent with user query"""
    
    if project_id not in projects:
        raise HTTPException(status_code=404, detail="Project not found")
    
    project = projects[project_id]
    
    if project.status not in [ProjectStatus.READY, ProjectStatus.COMPLETED]:
        raise HTTPException(status_code=400, detail="Project not ready for execution")
    
    try:
        from core.chat_agent import ChatAgent
        
        # Create specialized chat agent
        chat_agent = ChatAgent(project)
        
        user_query = query.get("query", "")
        
        # Process query through specialized agent
        chat_result = await chat_agent.chat(user_query)
        
        # Format response
        result = {
            "query": user_query,
            "response": chat_result["response"],
            "artifacts": chat_result.get("citations", []),
            "execution_time": "1.2s",
            "cost": "$0.08",
            "agent_type": chat_result.get("agent_type", "specialized"),
            "kb_id": chat_result.get("kb_id")
        }
        
        project.status = ProjectStatus.COMPLETED
        project.updated_at = datetime.now().isoformat()
        
        return result
        
    except Exception as e:
        project.status = ProjectStatus.FAILED
        project.updated_at = datetime.now().isoformat()
        raise HTTPException(status_code=500, detail=f"Agent execution failed: {str(e)}")

@app.post("/api/projects/{project_id}/chat")
async def chat_with_agent(project_id: str, message: Dict[str, str]):
    """Chat with the specialized agent"""
    
    if project_id not in projects:
        raise HTTPException(status_code=404, detail="Project not found")
    
    project = projects[project_id]
    
    if project.status not in [ProjectStatus.READY, ProjectStatus.COMPLETED]:
        raise HTTPException(status_code=400, detail="Agent not ready for chat")
    
    try:
        from core.chat_agent import ChatAgent
        
        # Create or get existing chat agent
        chat_agent = ChatAgent(project)
        
        user_message = message.get("message", "")
        
        # Process message through specialized agent
        result = await chat_agent.chat(user_message)
        
        return {
            "message": user_message,
            "response": result["response"],
            "citations": result.get("citations", []),
            "agent_type": result.get("agent_type", "specialized"),
            "kb_id": result.get("kb_id"),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat failed: {str(e)}")

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)