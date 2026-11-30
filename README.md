# EnterpriseOps AI Platform
## Enterprise Business Operations AI Agent

### 1. Project Overview

EnterpriseOps AI is an AI-powered business operations assistant designed to automate business tasks while maintaining security, human oversight, and operational control.

The platform uses an AI agent to understand business requests, select appropriate tools, retrieve company information, and perform authorized business operations.

### 2. Key Features

- **AI Agent:** Understands and processes business requests.
- **Sales Query:** Retrieves sales information from the business database.
- **Knowledge Base (RAG):** Retrieves relevant company policy information.
- **Calculator:** Performs business calculations.
- **CRM Management:** Supports mock CRM record updates.
- **Human Approval:** Requires approval before sensitive operations.
- **Guardrails:** Protects against prompt injection and unsafe inputs or outputs.
- **Audit Logging:** Records agent execution activities and masks sensitive information.
- **Cost Control:** Enforces hourly execution, token, and step limits.
- **Agent Memory:** Supports short-term and long-term memory.

### 3. Technology Stack

**Backend**
- Python
- FastAPI
- Groq API
- Pydantic

**AI and Retrieval**
- Large Language Models
- Sentence Transformers
- all-MiniLM-L6-v2
- Retrieval-Augmented Generation (RAG)

**Database and Storage**
- SQLite
- Vector-based memory and retrieval components

**Frontend**
- React
- Vite
- JavaScript
- CSS

**Testing**
- Pytest

## 4. Project Structure

```text
enterprises_business_operations_ai/
│
├── app/
│
├── tools/
│   ├── calculator_tool.py
│   ├── crm_tool.py
│   ├── email_tool.py
│   ├── knowledge_tool.py
│   └── sales_tool.py
│
├── data/
│   ├── documents/
│   │   └── company_policy.txt
│   ├── sample_data/
│   │   └── sales_data.csv
│   └── enterpriseops.db
│
├── documentation/
│   ├── EnterpriseOps_AI_Project_Presentation.pptx
│   └── EnterpriseOps_AI_Project_Report.pdf
│
├── tests/
│   ├── test_agent.py
│   ├── test_api.py
│   ├── test_approval.py
│   ├── test_audit.py
│   ├── test_cost_control.py
│   ├── test_guardrails.py
│   ├── test_memory.py
│   └── test_tool_registry.py
│
├── ui/
│   └── React frontend
│
├── logs/
├── outputs/
│
├── screenshots/
│   ├── 01_dashboard.jpg
│   ├── 02_sales_query.jpg
│   ├── 03_agent_execution.jpg
│   ├── 04_approval_audit_trail.jpg
│   ├── 05_audit_trail.jpg
│   └── 06_guardrails.jpg
│
├── main.py
├── verify_database.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

### 5. Installation and Setup

**Step 1: Clone or open the project**

```bash
cd enterprises_business_operations_ai
```

**Step 2: Create virtual environment**

```bash
python -m venv venv
```

**Step 3: Activate virtual environment**

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

**Step 4: Install dependencies**

```bash
pip install -r requirements.txt
```

**Step 5: Configure environment variables**

Create and configure the `.env` file using `.env.example`.

Add the required API credentials and application configuration.

Never upload API keys or secrets to GitHub.

### 6. Run the Backend

```bash
uvicorn app.api:app --host 127.0.0.1 --port 8000
```

Backend URL:

http://127.0.0.1:8000

API Documentation:

http://127.0.0.1:8000/docs

### 7. Run the Frontend

Open another terminal:

```bash
cd ui
npm install
npm run dev
```

Frontend URL:

http://localhost:5173

### 8. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | Health check |
| POST | /run | Execute AI agent |
| GET | /pending-actions | View pending approvals |
| POST | /approve/{action_id} | Approve an action |
| POST | /reject/{action_id} | Reject an action |
| GET | /runs/{run_id} | Retrieve run audit |
| GET | /usage | View usage information |

### 9. Human Approval Workflow

Sensitive business operations require human approval before execution.

Example:

1. User requests a CRM record update.
2. AI agent identifies the sensitive operation.
3. Approval request is created.
4. The action remains pending.
5. Authorized user approves or rejects the action.
6. Approved mock operation executes.
7. Execution result is recorded in the audit trail.

### 10. Security and Governance

The platform includes:

- Input validation
- Prompt injection protection
- Output validation
- PII masking
- Risk classification
- Human approval controls
- Audit logging
- Token and execution limits

### 11. Testing

Run the automated test suite:

```bash
python -m pytest -v
```

**Latest verified test result:**

- Total tests: 86
- Passed: 86
- Failed: 0
- Execution time: 18.40 seconds

### 12. Project Objective

The objective of EnterpriseOps AI is to demonstrate how AI agents can support enterprise business operations through tool execution, knowledge retrieval, human approval, security guardrails, auditability, and cost management.

### 13. Conclusion

EnterpriseOps AI demonstrates an enterprise-oriented AI agent architecture that combines automation with human oversight and operational governance.

**Project Name:** EnterpriseOps AI Platform  
**Version:** 1.0.0  
**Project Type:** Enterprise Business Operations AI Agent