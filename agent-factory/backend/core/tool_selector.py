from typing import List
from .models import AgentSpec, ToolPack, Modality

class ToolSelector:
    """Selects appropriate tool packs based on agent specifications"""
    
    def __init__(self):
        self.available_packs = self._initialize_tool_packs()
    
    def select_packs(self, spec: AgentSpec) -> List[ToolPack]:
        """Select tool packs based on modalities and compliance requirements"""
        selected_packs = []
        
        # Core packs based on modalities
        for modality in spec.modalities:
            if modality == Modality.EHR_TABLES:
                selected_packs.append(self.available_packs["ehr_pack"])
            elif modality == Modality.IMAGING:
                selected_packs.append(self.available_packs["imaging_pack"])
            elif modality == Modality.GENOMICS:
                selected_packs.append(self.available_packs["genomics_pack"])
            elif modality == Modality.LITERATURE:
                selected_packs.append(self.available_packs["literature_pack"])
        
        # Always add compliance pack if needed
        if any(comp in ["HIPAA", "deid_text"] for comp in spec.compliance):
            selected_packs.append(self.available_packs["compliance_pack"])
        
        # Always add visualization pack for outputs
        selected_packs.append(self.available_packs["viz_pack"])
        
        return selected_packs
    
    def _initialize_tool_packs(self) -> dict:
        """Initialize available tool packs"""
        return {
            "ehr_pack": ToolPack(
                name="ehr_pack",
                description="EHR data processing and analysis",
                tools=["load_ehr", "clean_table", "validate_ehr", "cohort_builder"],
                dependencies=["pandas", "numpy"]
            ),
            
            "imaging_pack": ToolPack(
                name="imaging_pack", 
                description="Medical imaging processing",
                tools=["load_dicom", "segment_image", "extract_features", "anonymize_dicom"],
                dependencies=["pydicom", "monai", "itk"]
            ),
            
            "genomics_pack": ToolPack(
                name="genomics_pack",
                description="Genomics data analysis",
                tools=["parse_vcf", "annotate_variants", "filter_variants", "pathway_analysis"],
                dependencies=["biopython", "pysam", "bcftools"]
            ),
            
            "literature_pack": ToolPack(
                name="literature_pack",
                description="Literature search and analysis",
                tools=["search_pubmed", "extract_abstracts", "summarize_papers", "cite_sources"],
                dependencies=["biopython", "requests"]
            ),
            
            "compliance_pack": ToolPack(
                name="compliance_pack",
                description="PHI de-identification and compliance",
                tools=["deidentify_text", "phi_detector", "audit_logger", "redact_phi"],
                dependencies=["spacy", "presidio"]
            ),
            
            "viz_pack": ToolPack(
                name="viz_pack",
                description="Data visualization and reporting",
                tools=["create_plots", "generate_report", "export_pdf", "create_dashboard"],
                dependencies=["matplotlib", "plotly", "reportlab", "python-docx"]
            )
        }