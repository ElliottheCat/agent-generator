export interface AgentSpec {
  title: string;
  requester: string;
  modalities: Modality[];
  tasks: string[];
  outputs: string[];
  compliance: ComplianceType[];
  preferences: Preferences;
}

export enum Modality {
  EHR_TABLES = "EHR_tables",
  IMAGING = "imaging", 
  GENOMICS = "genomics",
  LITERATURE = "literature"
}

export enum ComplianceType {
  HIPAA = "HIPAA",
  DEID_TEXT = "deid_text", 
  AUDIT_LOGS = "audit_logs"
}

export interface Preferences {
  latency: "low" | "medium" | "high";
  budget: "low" | "med" | "high";
}

export interface Project {
  id: string;
  name: string;
  spec: AgentSpec;
  status: ProjectStatus;
  template_id?: string;
  created_at: string;
  updated_at: string;
  artifacts: string[];
}

export enum ProjectStatus {
  CREATED = "created",
  GENERATING = "generating", 
  READY = "ready",
  RUNNING = "running",
  COMPLETED = "completed",
  FAILED = "failed"
}

export interface PlanNode {
  id: string;
  type: "tool" | "agent";
  name: string;
  inputs: string[];
  outputs: string[];
}

export interface PlanGraph {
  nodes: PlanNode[];
  edges: Array<{from: string; to: string}>;
}

export interface AgentTemplate {
  id: string;
  name: string;
  description: string;
  spec: AgentSpec;
  plan_graph: PlanGraph;
  code: string;
  prompts: Record<string, string>;
  created_at: string;
}

export interface ExecutionResult {
  query: string;
  response: string;
  artifacts: string[];
  execution_time: string;
  cost: string;
}