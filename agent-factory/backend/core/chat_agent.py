import boto3
from typing import Dict, List, Optional
from strands import Agent
from strands.models import BedrockModel
from strands.tools import tool
from .models import AgentSpec, Project

class ChatAgent:
    """Specialized chat agent that connects to Bedrock Knowledge Base"""
    
    def __init__(self, project: Project, region: str = "us-west-2"):
        self.project = project
        self.region = region
        self.kb_id = f"kb-{project.name.lower().replace(' ', '-')}"
        
        # Initialize Bedrock clients
        self.bedrock_runtime = boto3.client('bedrock-runtime', region_name=region)
        self.bedrock_agent = boto3.client('bedrock-agent-runtime', region_name=region)
        
        # Create the specialized agent
        self.agent = self._create_specialized_agent()
    
    def _create_specialized_agent(self) -> Agent:
        """Create agent specialized for the project's domain"""
        
        # Select model based on preferences
        model_id = self._select_model()
        
        model = BedrockModel(
            model_id=model_id,
            temperature=0.3,
            region_name=self.region
        )
        
        # Create system prompt based on project spec
        system_prompt = self._create_system_prompt()
        
        # Initialize agent with domain-specific tools
        agent = Agent(
            model=model,
            tools=self._get_domain_tools(),
            system_prompt=system_prompt
        )
        
        return agent
    
    def _select_model(self) -> str:
        """Select appropriate model based on project requirements"""
        
        # For medical/research applications, use Claude for better reasoning
        if any(mod in ["literature", "EHR_tables"] for mod in self.project.spec.modalities):
            return "anthropic.claude-3-sonnet-20240229-v1:0"
        
        # For general applications, can use other models
        return "anthropic.claude-3-haiku-20240307-v1:0"
    
    def _create_system_prompt(self) -> str:
        """Create specialized system prompt based on project specification"""
        
        modalities_text = ", ".join(self.project.spec.modalities)
        tasks_text = "; ".join(self.project.spec.tasks)
        compliance_text = ", ".join(self.project.spec.compliance)
        
        prompt = f"""You are a specialized research assistant for the {self.project.name} project.

Your expertise covers: {modalities_text}

Your primary tasks are: {tasks_text}

Compliance requirements: {compliance_text}

Guidelines:
1. Always provide evidence-based responses with citations
2. When analyzing data, explain your methodology clearly
3. If dealing with PHI, ensure all responses are de-identified
4. Cite sources from the knowledge base when available
5. If uncertain, acknowledge limitations and suggest next steps
6. Provide actionable insights relevant to the research question

You have access to a specialized knowledge base containing relevant medical literature, clinical guidelines, and research data."""

        return prompt
    
    def _get_domain_tools(self) -> List:
        """Get tools specific to the project's domain"""
        tools = []
        
        # Always include KB retrieval
        tools.append(self._create_kb_tool())
        
        # Add domain-specific tools based on modalities
        if "EHR_tables" in self.project.spec.modalities:
            tools.append(self._create_ehr_analysis_tool())
        
        if "literature" in self.project.spec.modalities:
            tools.append(self._create_literature_search_tool())
        
        if "imaging" in self.project.spec.modalities:
            tools.append(self._create_imaging_tool())
        
        return tools
    
    def _create_kb_tool(self):
        """Create knowledge base retrieval tool"""
        
        @tool
        def retrieve_knowledge(query: str, max_results: int = 5) -> str:
            """Retrieve relevant information from the specialized knowledge base"""
            try:
                response = self.bedrock_agent.retrieve(
                    knowledgeBaseId=self.kb_id,
                    retrievalQuery={'text': query},
                    retrievalConfiguration={
                        'vectorSearchConfiguration': {
                            'numberOfResults': max_results,
                            'overrideSearchType': 'HYBRID'
                        }
                    }
                )
                
                results = []
                for result in response.get('retrievalResults', []):
                    content = result.get('content', {}).get('text', '')
                    score = result.get('score', 0)
                    source = result.get('location', {}).get('s3Location', {}).get('uri', 'Unknown')
                    
                    results.append({
                        'content': content,
                        'score': score,
                        'source': source
                    })
                
                # Format results for the agent
                formatted_results = []
                for i, result in enumerate(results, 1):
                    formatted_results.append(
                        f"Result {i} (Score: {result['score']:.2f}):\n"
                        f"Source: {result['source']}\n"
                        f"Content: {result['content']}\n"
                    )
                
                return "\n---\n".join(formatted_results)
                
            except Exception as e:
                return f"Error retrieving from knowledge base: {str(e)}"
        
        return retrieve_knowledge
    
    def _create_ehr_analysis_tool(self):
        """Create EHR analysis tool"""
        
        @tool
        def analyze_ehr_data(query: str, cohort_criteria: str = "") -> str:
            """Analyze EHR data based on research criteria"""
            
            # Retrieve relevant EHR schemas and guidelines
            kb_context = self.bedrock_agent.retrieve(
                knowledgeBaseId=self.kb_id,
                retrievalQuery={'text': f"EHR analysis {query} {cohort_criteria}"},
                retrievalConfiguration={
                    'vectorSearchConfiguration': {
                        'numberOfResults': 3
                    }
                }
            )
            
            context_text = ""
            for result in kb_context.get('retrievalResults', []):
                context_text += result.get('content', {}).get('text', '') + "\n"
            
            analysis = f"""EHR Analysis for: {query}
            
Cohort Criteria: {cohort_criteria}

Based on knowledge base context:
{context_text}

Analysis Steps:
1. Data validation and quality checks
2. Cohort identification based on criteria
3. Statistical analysis of relevant variables
4. Clinical significance assessment

Note: This is a simulated analysis. In production, this would connect to actual EHR systems with proper security and compliance measures."""
            
            return analysis
        
        return analyze_ehr_data
    
    def _create_literature_search_tool(self):
        """Create literature search tool"""
        
        @tool
        def search_literature(topic: str, study_type: str = "all") -> str:
            """Search medical literature for relevant studies"""
            
            # Search knowledge base for literature
            response = self.bedrock_agent.retrieve(
                knowledgeBaseId=self.kb_id,
                retrievalQuery={'text': f"literature review {topic} {study_type}"},
                retrievalConfiguration={
                    'vectorSearchConfiguration': {
                        'numberOfResults': 5
                    }
                }
            )
            
            literature_results = []
            for result in response.get('retrievalResults', []):
                content = result.get('content', {}).get('text', '')
                source = result.get('location', {}).get('s3Location', {}).get('uri', 'Unknown')
                
                literature_results.append({
                    'content': content,
                    'source': source
                })
            
            summary = f"Literature Search Results for: {topic}\n\n"
            
            for i, result in enumerate(literature_results, 1):
                summary += f"Study {i}:\n"
                summary += f"Source: {result['source']}\n"
                summary += f"Abstract/Content: {result['content'][:500]}...\n\n"
            
            return summary
        
        return search_literature
    
    def _create_imaging_tool(self):
        """Create medical imaging analysis tool"""
        
        @tool
        def analyze_imaging(imaging_type: str, clinical_question: str) -> str:
            """Analyze medical imaging based on clinical question"""
            
            # Retrieve imaging protocols and guidelines
            kb_context = self.bedrock_agent.retrieve(
                knowledgeBaseId=self.kb_id,
                retrievalQuery={'text': f"medical imaging {imaging_type} {clinical_question}"},
                retrievalConfiguration={
                    'vectorSearchConfiguration': {
                        'numberOfResults': 3
                    }
                }
            )
            
            context_text = ""
            for result in kb_context.get('retrievalResults', []):
                context_text += result.get('content', {}).get('text', '') + "\n"
            
            analysis = f"""Medical Imaging Analysis
            
Imaging Type: {imaging_type}
Clinical Question: {clinical_question}

Relevant Guidelines from Knowledge Base:
{context_text}

Analysis Framework:
1. Image acquisition protocols
2. Quality assessment criteria
3. Diagnostic interpretation guidelines
4. Clinical correlation requirements
5. Reporting standards

Note: This provides guidance based on established protocols. Actual imaging analysis requires qualified radiologists."""
            
            return analysis
        
        return analyze_imaging
    
    async def chat(self, message: str) -> Dict[str, any]:
        """Process chat message and return response with citations"""
        
        try:
            # Use the specialized agent to process the message
            response = self.agent(message)
            
            # Extract any citations or sources mentioned
            citations = self._extract_citations(response)
            
            return {
                "response": response,
                "citations": citations,
                "agent_type": "specialized",
                "kb_id": self.kb_id
            }
            
        except Exception as e:
            return {
                "response": f"I apologize, but I encountered an error: {str(e)}. Please try rephrasing your question.",
                "citations": [],
                "agent_type": "error",
                "kb_id": self.kb_id
            }
    
    def _extract_citations(self, response: str) -> List[str]:
        """Extract citations from agent response"""
        citations = []
        
        # Look for common citation patterns
        import re
        
        # Look for source mentions
        source_pattern = r'Source: ([^\n]+)'
        sources = re.findall(source_pattern, response)
        citations.extend(sources)
        
        # Look for study references
        study_pattern = r'Study \d+:'
        if re.search(study_pattern, response):
            citations.append("Medical Literature")
        
        # Look for knowledge base references
        if "knowledge base" in response.lower():
            citations.append("Specialized Knowledge Base")
        
        return list(set(citations))  # Remove duplicates