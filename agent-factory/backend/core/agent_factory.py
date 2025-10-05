import boto3
from typing import Dict, List
from strands import Agent
from strands.models import BedrockModel
from strands.tools import tool
from .models import AgentSpec, PlanGraph, PlanNode, ToolPack
from .tool_selector import ToolSelector
from .code_generator import CodeGenerator

class AgentFactory:
    """Main factory class that orchestrates agent creation"""
    
    def __init__(self, region: str = "us-west-2"):
        self.region = region
        self.tool_selector = ToolSelector()
        self.code_generator = CodeGenerator()
        
    def create_agent_from_spec(self, spec: AgentSpec) -> Dict:
        """Main entry point: converts AgentSpec to working agent"""
        
        # 1. Design & Synthesis
        plan_graph = self._design_plan_graph(spec)
        tool_packs = self._select_tool_packs(spec)
        
        # 2. Scaffold & Generate
        agent_code = self._generate_agent_code(spec, plan_graph, tool_packs)
        prompts = self._generate_prompts(spec, tool_packs)
        
        # 3. Create Knowledge Base
        kb_id = self._create_knowledge_base(spec)
        
        return {
            "spec": spec,
            "plan_graph": plan_graph,
            "tool_packs": tool_packs,
            "code": agent_code,
            "prompts": prompts,
            "kb_id": kb_id
        }
    
    def _design_plan_graph(self, spec: AgentSpec) -> PlanGraph:
        """Convert AgentSpec into executable plan graph"""
        nodes = []
        edges = []
        
        # Create nodes based on modalities and tasks
        if "EHR_tables" in spec.modalities:
            nodes.extend([
                PlanNode(id="load_ehr", type="tool", name="load_ehr", inputs=["file_path"], outputs=["raw_data"]),
                PlanNode(id="clean_ehr", type="tool", name="clean_table", inputs=["raw_data"], outputs=["clean_data"])
            ])
            edges.append({"from": "load_ehr", "to": "clean_ehr"})
            
        if "HIPAA" in spec.compliance:
            nodes.append(PlanNode(id="deidentify", type="tool", name="deidentify_text", inputs=["clean_data"], outputs=["deid_data"]))
            edges.append({"from": "clean_ehr", "to": "deidentify"})
            
        if "literature" in spec.modalities:
            nodes.append(PlanNode(id="literature_search", type="tool", name="search_literature", inputs=["query"], outputs=["papers"]))
            
        # Always add KB storage and retrieval
        nodes.extend([
            PlanNode(id="store_kb", type="tool", name="store_kb", inputs=["deid_data"], outputs=["kb_stored"]),
            PlanNode(id="retrieve_kb", type="tool", name="retrieve_kb", inputs=["query"], outputs=["context"]),
            PlanNode(id="generate_report", type="tool", name="generate_report", inputs=["context"], outputs=["report"])
        ])
        
        return PlanGraph(nodes=nodes, edges=edges)
    
    def _select_tool_packs(self, spec: AgentSpec) -> List[ToolPack]:
        """Select appropriate tool packs based on spec"""
        return self.tool_selector.select_packs(spec)
    
    def _generate_agent_code(self, spec: AgentSpec, plan_graph: PlanGraph, tool_packs: List[ToolPack]) -> str:
        """Generate the actual agent code"""
        return self.code_generator.generate_code(spec, plan_graph, tool_packs)
    
    def _generate_prompts(self, spec: AgentSpec, tool_packs: List[ToolPack]) -> Dict[str, str]:
        """Generate prompts for the agent"""
        prompts = {
            "system": f"""You are a research assistant specialized in {', '.join(spec.modalities)}.
Your tasks: {'; '.join(spec.tasks)}
Always cite sources and maintain {', '.join(spec.compliance)} compliance.""",
            
            "planner": "Convert the user request into a sequence of tool calls based on the available tools.",
            
            "retriever": "Search the knowledge base for relevant information. Always include citations.",
            
            "summarizer": "Summarize findings in sections: Methods, Results, Limitations. Include all citations."
        }
        
        # Add compliance-specific prompts
        if "HIPAA" in spec.compliance:
            prompts["phi_guard"] = "Never include PHI (names, MRNs, dates, addresses) in responses. Redact if found."
            
        return prompts
    
    def _create_knowledge_base(self, spec: AgentSpec) -> str:
        """Create Bedrock Knowledge Base for the project"""
        # Simplified KB creation - in real implementation would use Bedrock API
        kb_id = f"kb-{spec.title.lower().replace(' ', '-')}"
        return kb_id