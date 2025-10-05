# 🎛️ Agent Factory

**One sentence**: Researchers describe a goal; Agent-Factory assembles and launches a custom agent (or multi-agent workflow) using Strands SDK, Bedrock Knowledge Bases, and vetted tool packs.

## 🚀 Quick Start

### Backend Setup

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

```bash
cd frontend
npm install
npm run serve
```

Visit `http://localhost:3000` to access the Agent Factory interface.

## 📁 Project Structure

```
agent-factory/
├── backend/                 # Python FastAPI backend
│   ├── app/
│   │   └── main.py         # FastAPI application
│   ├── core/
│   │   ├── models.py       # Pydantic data models
│   │   ├── agent_factory.py # Main factory orchestrator
│   │   ├── tool_selector.py # Tool pack selection logic
│   │   └── code_generator.py # Agent code generation
│   ├── tool_packs/         # Modular tool implementations
│   ├── templates/          # Agent templates catalog
│   └── requirements.txt
├── frontend/               # Vue.js + TypeScript frontend
│   ├── src/
│   │   ├── components/     # Vue components
│   │   ├── views/          # Page views
│   │   ├── services/       # API services
│   │   ├── types/          # TypeScript definitions
│   │   └── main.ts
│   └── package.json
└── docs/                   # Documentation
```

## 🔄 Lifecycle (End-to-End)

### 1. Intake & Scoping
- **Input**: Researcher describes goal via web form
- **Collect**: Modality, data locations, compliance constraints, target outputs
- **Output**: Normalized Agent Spec

### 2. Design & Synthesis  
- **Process**: Model picker, prompt strategy, tool pack selection
- **Output**: Composable Plan Graph (nodes = tools/agents; edges = data flow)

### 3. Scaffold & Generate
- **Process**: Use Strands Builder to emit code, create Bedrock KB namespaces
- **Output**: Working agent code with tools, prompts, and guards

### 4. Provision & Bind
- **Process**: Bind credentials, register tools, configure compliance
- **Output**: Deployed agent ready for execution

### 5. Launch & Execute
- **Process**: Researcher uploads data and asks questions
- **Output**: Results with plots, reports, and audit trails

## 🛠️ Tool Packs

The system uses modular tool packs that can be mixed and matched:

- **`ehr_pack`**: EHR data processing and analysis
- **`imaging_pack`**: Medical imaging (DICOM, MONAI, MedSAM)  
- **`genomics_pack`**: Genomics analysis (VCF, annotation, pathways)
- **`literature_pack`**: PubMed search and literature analysis
- **`compliance_pack`**: PHI de-identification and audit logging
- **`viz_pack`**: Data visualization and report generation

## 📊 Example Agent Specs

### HbA1c Cohort Explorer
```yaml
title: "HbA1c Cohort Explorer"
requester: "UCLA Endocrinology Lab"
modalities: ["EHR_tables", "literature"]
tasks:
  - "Clean EHR CSVs and de-identify PHI"
  - "Build cohort: HbA1c > 8 in 2024"
  - "Summarize latest management guidelines"
outputs: ["cohort_table.csv", "plots.pdf", "1-page summary.docx"]
compliance: ["HIPAA", "deid_text", "audit_logs"]
preferences: { latency: "low", budget: "med" }
```

## 🔒 Compliance & Safety

- **PHI Protection**: Automatic de-identification before storage
- **Audit Logging**: Complete trail of tool calls and data access
- **Guardrails**: Domain-specific safety prompts and refusal mechanisms
- **Data Residency**: Workspace-scoped KB namespaces

## 🎯 Success Metrics

- **Time to first working agent**: < 10 minutes
- **PHI leakage**: Zero in evaluation harness  
- **Grounded answers**: > 95% with proper citations
- **Reusability**: Templates shared across research teams

## 🧪 Demo Flow

1. **Describe Goal**: "I need to analyze HbA1c trends in diabetic patients"
2. **Generate Agent**: System creates custom agent with EHR + literature tools
3. **Upload Data**: Researcher uploads CSV file
4. **Ask Questions**: "Show me patients with HbA1c > 8 in 2024"
5. **Get Results**: Cohort table, visualizations, and summary report
6. **Share Template**: Save successful agent for team reuse

## 🔧 Development

### Adding New Tool Packs

1. Create tool pack definition in `backend/core/tool_selector.py`
2. Implement tool methods in `backend/core/code_generator.py`
3. Add frontend UI components if needed

### Extending Agent Types

1. Add new modalities to `backend/core/models.py`
2. Update tool selection logic in `tool_selector.py`
3. Add corresponding UI elements in frontend

## 📚 API Documentation

Once the backend is running, visit `http://localhost:8000/docs` for interactive API documentation.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details.