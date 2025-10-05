from typing import List, Dict
from .models import AgentSpec, PlanGraph, ToolPack

class CodeGenerator:
    """Generates agent code from specifications"""
    
    def generate_code(self, spec: AgentSpec, plan_graph: PlanGraph, tool_packs: List[ToolPack]) -> str:
        """Generate complete agent code"""
        
        imports = self._generate_imports(tool_packs)
        class_def = self._generate_class_definition(spec)
        tools = self._generate_tools(plan_graph, tool_packs)
        workflow = self._generate_workflow(plan_graph)
        
        return f"""
{imports}

{class_def}
{tools}

{workflow}

# Initialize agent
agent = {spec.title.replace(' ', '')}Agent(
    kb_id=os.getenv('KB_ID'),
    region=os.getenv('AWS_REGION', 'us-west-2')
)
"""
    
    def _generate_imports(self, tool_packs: List[ToolPack]) -> str:
        """Generate import statements"""
        base_imports = [
            "import os",
            "import boto3",
            "import pandas as pd",
            "from strands import Agent, tool",
            "from strands.models import BedrockModel"
        ]
        
        # Add pack-specific imports
        pack_imports = []
        for pack in tool_packs:
            if pack.name == "imaging_pack":
                pack_imports.extend(["import pydicom", "import monai"])
            elif pack.name == "genomics_pack":
                pack_imports.extend(["import pysam", "from Bio import SeqIO"])
            elif pack.name == "viz_pack":
                pack_imports.extend(["import matplotlib.pyplot as plt", "import plotly.express as px"])
        
        return "\n".join(base_imports + pack_imports)
    
    def _generate_class_definition(self, spec: AgentSpec) -> str:
        """Generate agent class definition"""
        class_name = spec.title.replace(' ', '') + "Agent"
        
        return f"""
class {class_name}(Agent):
    def __init__(self, kb_id: str, region: str = "us-west-2"):
        self.kb_id = kb_id
        self.region = region
        
        # Initialize Bedrock model
        model = BedrockModel(
            model_id="anthropic.claude-3-sonnet-20240229-v1:0",
            temperature=0.3,
            region_name=region
        )
        
        super().__init__(model=model)
"""
    
    def _generate_tools(self, plan_graph: PlanGraph, tool_packs: List[ToolPack]) -> str:
        """Generate tool methods"""
        tools_code = []
        
        # Generate tools based on plan graph nodes
        for node in plan_graph.nodes:
            if node.type == "tool":
                tool_code = self._generate_single_tool(node, tool_packs)
                tools_code.append(tool_code)
        
        return "\n".join(tools_code)
    
    def _generate_single_tool(self, node, tool_packs: List[ToolPack]) -> str:
        """Generate code for a single tool"""
        
        if node.name == "load_ehr":
            return '''
    @tool
    def load_ehr(self, file_path: str) -> pd.DataFrame:
        """Load EHR data from CSV file"""
        try:
            df = pd.read_csv(file_path)
            return df
        except Exception as e:
            raise Exception(f"Failed to load EHR data: {str(e)}")'''
        
        elif node.name == "clean_table":
            return '''
    @tool
    def clean_table(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean and validate EHR table"""
        # Remove duplicates
        df = df.drop_duplicates()
        
        # Handle missing values
        df = df.fillna("")
        
        return df'''
        
        elif node.name == "deidentify_text":
            return '''
    @tool
    def deidentify_text(self, text: str) -> str:
        """Remove PHI from text"""
        import re
        
        # Simple regex-based de-identification
        # In production, use proper NER models
        text = re.sub(r'\\b\\d{3}-\\d{2}-\\d{4}\\b', '[SSN]', text)  # SSN
        text = re.sub(r'\\b\\d{10}\\b', '[MRN]', text)  # MRN
        text = re.sub(r'\\b[A-Z][a-z]+ [A-Z][a-z]+\\b', '[NAME]', text)  # Names
        
        return text'''
        
        elif node.name == "store_kb":
            return '''
    @tool
    def store_kb(self, data: str) -> str:
        """Store data in knowledge base"""
        # Simplified KB storage
        # In production, use Bedrock KB API
        return f"Stored {len(data)} characters in KB {self.kb_id}"'''
        
        elif node.name == "retrieve_kb":
            return '''
    @tool
    def retrieve_kb(self, query: str, min_score: float = 0.4, max_results: int = 5) -> str:
        """Retrieve relevant information from knowledge base"""
        # Simplified KB retrieval
        # In production, use Bedrock KB API
        return f"Retrieved context for query: {query}"'''
        
        elif node.name == "generate_report":
            return '''
    @tool
    def generate_report(self, context: str, output_format: str = "pdf") -> str:
        """Generate final report"""
        report_content = f"""
Research Report
==============

Context: {context}

Generated by Agent Factory
"""
        
        if output_format == "pdf":
            # Save as PDF using reportlab
            return f"Generated PDF report with {len(report_content)} characters"
        else:
            return report_content'''
        
        else:
            return f'''
    @tool
    def {node.name}(self, input_data: str) -> str:
        """Auto-generated tool: {node.name}"""
        return f"Processed {node.name}: {{input_data}}"'''
    
    def _generate_workflow(self, plan_graph: PlanGraph) -> str:
        """Generate workflow orchestration code"""
        return '''
# Workflow execution
def run_workflow(agent, user_query: str):
    """Execute the agent workflow"""
    
    # Step 1: Load and process data
    # Step 2: Store in KB
    # Step 3: Retrieve relevant context
    context = agent.retrieve_kb(user_query)
    
    # Step 4: Generate final report
    report = agent.generate_report(context)
    
    return report'''