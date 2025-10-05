from pydantic import BaseModel
from typing import List, Dict, Optional, Any
from enum import Enum

class Modality(str, Enum):
    EHR_TABLES = "EHR_tables"
    IMAGING = "imaging"
    GENOMICS = "genomics"
    LITERATURE = "literature"

class ComplianceType(str, Enum):
    HIPAA = "HIPAA"
    DEID_TEXT = "deid_text"
    AUDIT_LOGS = "audit_logs"

class LatencyPreference(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

class BudgetPreference(str, Enum):
    LOW = "low"
    MEDIUM = "med"
    HIGH = "high"

class Preferences(BaseModel):
    latency: LatencyPreference
    budget: BudgetPreference

class AgentSpec(BaseModel):
    title: str
    requester: str
    modalities: List[Modality]
    tasks: List[str]
    outputs: List[str]
    compliance: List[ComplianceType]
    preferences: Preferences

class ToolPack(BaseModel):
    name: str
    description: str
    tools: List[str]
    dependencies: List[str]

class PlanNode(BaseModel):
    id: str
    type: str  # "tool" or "agent"
    name: str
    inputs: List[str]
    outputs: List[str]

class PlanGraph(BaseModel):
    nodes: List[PlanNode]
    edges: List[Dict[str, str]]  # {"from": "node_id", "to": "node_id"}

class AgentTemplate(BaseModel):
    id: str
    name: str
    description: str
    spec: AgentSpec
    plan_graph: PlanGraph
    code: str
    prompts: Dict[str, str]
    created_at: str
    
class ProjectStatus(str, Enum):
    CREATED = "created"
    GENERATING = "generating"
    READY = "ready"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"

class Project(BaseModel):
    id: str
    name: str
    spec: AgentSpec
    status: ProjectStatus
    template_id: Optional[str] = None
    created_at: str
    updated_at: str
    artifacts: List[str] = []