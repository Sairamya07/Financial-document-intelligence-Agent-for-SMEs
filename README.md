# 📊 Financial Document Intelligence Agent for SMEs

<div align="center">

![Python](https://img.shields.io/badge/Python-3.13-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi)
![React](https://img.shields.io/badge/React-Frontend-61DAFB?logo=react)
![TypeScript](https://img.shields.io/badge/TypeScript-Frontend-3178C6?logo=typescript)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?logo=sqlite)
![OpenAI](https://img.shields.io/badge/OpenAI-AI%20Powered-black?logo=openai)
![AI Agents](https://img.shields.io/badge/AI-Agentic%20System-purple)
![Render](https://img.shields.io/badge/Deployed%20on-Render-46E3B7?logo=render)

<br>

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&size=22&pause=1000&color=2563EB&center=true&vCenter=true&width=650&lines=Financial+Document+Intelligence+Agent;AI-Powered+Financial+Analysis+for+SMEs;Upload+%E2%80%A2+Analyze+%E2%80%A2+Understand+%E2%80%A2+Decide" alt="Typing Animation" />

<br>

### 🤖 AI-Powered Financial Analysis Platform for Small and Medium Enterprises

Upload financial documents and automatically extract meaningful financial insights, detect gaps, and generate forward-looking financial flags.

</div>

---

# 📌 Overview

The **Financial Document Intelligence Agent for SMEs** is a full-stack AI-powered application designed to help Small and Medium Enterprises understand their financial documents without requiring advanced financial or accounting expertise.

The system accepts financial documents such as:
- PDF financial statements & Bank statements
- CSV files & Excel spreadsheets
- Profit & Loss (P&L) statements & Balance sheets
- Operating expense transactions

The uploaded documents are processed, validated, parsed, and analyzed by specialized AI agents. The system generates a clear financial report containing:
1. **Current Financial Status**
2. **Gap Detections**
3. **Forward-Looking Flags**

The goal is to transform complex financial documents into simple, understandable business insights.

---

# 🖼️ Project Screenshots

<div align="center">

<!-- Replace the URLs below with your actual GitHub screenshot URLs -->
<img width="800" src="YOUR_SCREENSHOT_URL_1" alt="Financial Dashboard" />
<br><br>
<img width="800" src="YOUR_SCREENSHOT_URL_2" alt="Document Upload Interface" />
<br><br>
<img width="800" src="YOUR_SCREENSHOT_URL_3" alt="Financial Analysis Report" />
<br><br>
<img width="800" src="YOUR_SCREENSHOT_URL_4" alt="AI Financial Chatbot" />

</div>

---

# ✨ Key Features

### 📄 Financial Document Upload
Upload financial documents and process them through the document intelligence pipeline. Supported formats include PDF, CSV, Excel, and Image-based financial documents.

### 🤖 AI-Powered Financial Analysis
The system processes uploaded financial information and generates structured financial insights, focusing on financial metrics, revenue, expenses, financial status, gaps, and forward-looking indicators.

### 📊 Current Financial Status
Provides an overview of the current financial condition based on the uploaded documents, presenting relevant information such as Revenue, Expenses, Profit, and other available financial metrics. *(Note: Ensures accurate extraction to prevent zero-value outputs).*

### 🔍 Gap Detection
Analyzes financial information to identify potential gaps, missing information, or inconsistencies in the available financial data, helping SMEs understand areas that require further investigation.

### 🔮 Forward-Looking Flags
Provides forward-looking indicators based on the analyzed financial information to help users identify financial areas that may require attention going forward.

### 💬 Financial Document Chatbot
An AI chatbot that allows users to ask questions about their uploaded financial documents. It answers questions related to the document, responds to greetings, and firmly refuses unrelated out-of-domain questions (e.g., "I can only answer questions related to the uploaded financial document.").

### 🔐 Secure Authentication
Includes email/password login, user registration, Google Sign-In, forgot password functionality, password reset, and protected application routes.

### 📑 Structured & PDF Reports
Financial analysis is presented in a structured format (Current Status → Gap Detections → Forward-Looking Flags) and can be exported as a proper, professionally formatted PDF report.

---

# 🎯 Problem Statement

Small and Medium Enterprises often maintain financial information across multiple documents (Bank statements, P&L statements, Balance sheets, Expense records, Transaction data). 

Manually analyzing these documents can be:
- Time-consuming
- Difficult to scale
- Error-prone
- Difficult for non-financial users to understand

SMEs need a simple system that can transform raw financial documents into understandable financial insights.

---

# 💡 Solution

The Financial Document Intelligence Agent provides an AI-powered workflow for analyzing financial documents:

Financial Document → Document Upload → Document Validation → Document Parsing → Financial Data Extraction → AI Financial Analysis → Current Financial Status → Gap Detection → Forward-Looking Flags → Structured Report

---

# 🛠️ Tech Stack

### Frontend
- React.js, TypeScript, Vite
- HTML5, CSS3, Tailwind CSS
- React Router, Lucide React

### Backend
- Python, FastAPI, Uvicorn
- REST API, Pydantic, SQLAlchemy

### AI & Document Processing
- OpenAI API, AI Agents, Agent Orchestration
- Document-Aware AI Chatbot
- PDFPlumber, PyPDF, Pandas, OpenPyXL, Python Multipart

### Database & Authentication
- SQLite, SQLAlchemy
- Email/Password Authentication, Google OAuth, Token-Based Auth

### Development & Deployment Tools
- Git, GitHub, VS Code, Postman, Docker
- Render (for production deployment)

---

# 🏗️ System Architecture

```text
                         USER
                           │
                           ▼
                  ┌─────────────────┐
                  │ React Frontend  │
                  │ TypeScript/Vite │
                  └────────┬────────┘
                           │ REST API
                           ▼
                  ┌─────────────────┐
                  │ FastAPI Backend │
                  └────────┬────────┘
                           │
             ┌─────────────┼─────────────┐
             │             │             │
             ▼             ▼             ▼
        Authentication   Documents    Financial Data
                             │             │
                             ▼             │
                       Document Parser     │
                             │             │
                             ▼             │
                     Structured Data       │
                             │             │
                      ┌──────┼──────┐      │
                      ▼      ▼      ▼      │
                   Current  Gap   Forward  │
                    State  Agent   Flags   │
                      └──────┼──────┘      │
                             ▼             │
                      Orchestrator Agent   │
                             │             │
             └───────────────┼─────────────┘
                             ▼
                    Financial Intelligence
                             │
               ┌─────────────┼─────────────┐
               ▼             ▼             ▼
           Dashboard       Chatbot      PDF Report

🔄 Project Workflow
1.User Authentication: The user creates an account or signs in.
2.Upload Financial Document: The user uploads a supported financial document.
3.Document Validation: The application verifies that the document contains suitable financial information.
4.Document Parsing: The appropriate parser extracts information from the uploaded file.
5.Data Structuring: Extracted financial information is converted into structured data.
6.AI Analysis: Specialized AI agents analyze the financial information.
7.Financial Report: The system generates Current Financial Status, Gap Detections, and Forward-Looking Flags.
8.Dashboard: The results are displayed through the React dashboard.
9.AI Chatbot: Users can ask domain-specific questions about the uploaded financial document.
10.PDF Export: The financial analysis can be downloaded as a structured PDF report.

📡 API Example
Generate Financial Analysis
Request
http
POST /api/documents/{document_id}/analyze

Response
{
  "current_financial_status": {
    "revenue": "₹5,00,000",
    "expenses": "₹3,20,000",
    "profit": "₹1,80,000"
  },
  "gap_detections": [
    "Missing tax documentation for Q1",
    "Incomplete vendor payment records"
  ],
  "forward_looking_flags": [
    "Expense growth rate exceeds revenue growth rate",
    "Potential cash flow concern in next quarter"
  ]
}

💬 Chatbot Behavior Example
User: "What is the current revenue?"
AI: "The revenue reported in the uploaded financial document is ₹5,00,000."
User: "Who is the Prime Minister?"
AI: "I can only answer questions related to the uploaded financial document."

📂 Project Structure
Financial-document-intelligence-Agent-for-SMEs/
│
├── app/
│   ├── agents/                 # AI Agent logic (Current, Gap, Forward, Orchestrator)
│   ├── api/                    # API endpoints
│   ├── config/                 # Configuration settings
│   ├── database/               # Database connection and models
│   ├── middleware/             # Exception handlers and logging
│   ├── models/                 # SQLAlchemy models
│   ├── parsers/                # Document parsers (PDF, CSV, Excel, Image)
│   ├── routers/                # FastAPI routers (auth, documents, report, upload)
│   ├── schemas/                # Pydantic schemas
│   ├── services/               # Business logic services
│   ├── tests/                  # Backend test files
│   ├── utils/                  # Helper functions
│   └── main.py                 # FastAPI application entry point
│
├── web/
│   ├── public/
│   └── src/
│       ├── components/         # Reusable UI components
│       ├── layouts/            # Page layouts
│       ├── pages/              # Application pages
│       ├── routes/             # React Router configurations
│       ├── services/           # API service calls
│       ├── utils/              # Frontend helper functions
│       ├── App.tsx             # Main React component
│       └── main.tsx            # React entry point
│
├── sample_data/                # Sample financial documents for testing
├── docs/                       # Project documentation
├── requirements.txt            # Python dependencies
├── Dockerfile.backend          # Backend Docker configuration
├── Dockerfile.frontend         # Frontend Docker configuration
├── docker-compose.yml          # Docker Compose setup
├── run.py                      # Backend run script
├── run_tests.py                # Test execution script
├── .env.example                # Environment variables template
├── .gitignore
└── README.md

## ⚙️ Installation

### 1. Clone Repository

```bash
git clone https://github.com/Sairamya07/Financial-document-intelligence-Agent-for-SMEs.git

cd Financial-document-intelligence-Agent-for-SMEs
2. Backend Setup

Create and activate a Python virtual environment:

python -m venv venv

Windows:

venv\Scripts\activate

Install the required dependencies:

pip install -r requirements.txt

Start the FastAPI backend:

uvicorn app.main:app --reload

The backend will normally run at:

http://127.0.0.1:8000

API documentation:

http://127.0.0.1:8000/docs
3. Frontend Setup

Open another terminal:

cd web

Install frontend dependencies:

npm install

Start the React development server:

npm run dev

The frontend will normally be available at:

http://localhost:5173
🔐 Environment Variables

Create a .env file in the project root based on .env.example.

Example:

DATABASE_URL=sqlite:///./finance_agent.db
SECRET_KEY=your_secret_key
OPENAI_API_KEY=your_openai_api_key
UPLOAD_DIRECTORY=uploads
GOOGLE_CLIENT_ID=your_google_client_id

Note: Use the exact environment variable names required by your project's .env.example and configuration files.

⚠️ Never commit your real .env file, passwords, OAuth secrets, or API keys to GitHub.

🧪 Testing

Run the project backend tests:

python run_tests.py

You can also run the Python test suite directly with:

pytest
🐳 Docker

The project contains Docker configuration for containerization.

Build and start the application:

docker compose up --build

Run the containers in the background:

docker compose up -d

Stop the containers:

docker compose down
☁️ Deployment

The backend is deployed using Render.

Backend

Production backend:

https://financial-document-intelligence-agent-0p5j.onrender.com

FastAPI documentation:

https://financial-document-intelligence-agent-0p5j.onrender.com/docs
Frontend

The React frontend can be deployed separately as a static web service using platforms such as:

Render
Vercel
Netlify

For production deployment, configure the frontend API URL to point to the deployed backend instead of the local development server.

Example:

VITE_API_URL=https://financial-document-intelligence-agent-0p5j.onrender.com

Then create the production frontend build:

cd web
npm install
npm run build

The production files will be generated inside:

web/dist/
🔒 Security

The application follows several security practices:

🔐 Environment variables for secrets and API keys
🛡️ Token-based authentication
🔒 Protected application routes
📄 Financial document validation
🔑 Secure password hashing
🚫 Sensitive credentials excluded from source control
📝 API request logging
⚠️ Exception handling
🔍 Document-based AI responses
📊 Financial insights grounded in uploaded document data
📈 Future Enhancements
📊 Advanced financial dashboards with historical trend analysis
📄 Support for additional financial document formats
💰 Automated cash-flow forecasting
🔍 Advanced financial anomaly detection
🤖 Improved multi-agent reasoning and RAG
📑 Multi-document financial comparison
📈 Advanced financial trend visualization
📱 Mobile application support
🌍 Multi-language support for global SMEs
☁️ Cloud database integration
⚠️ Limitations
The quality of analysis depends on the quality and clarity of the uploaded financial data.
AI-generated insights should be reviewed by a human before making important financial decisions.
Missing information cannot be reliably generated when it is completely absent from the uploaded documents.
Internet connectivity may be required for AI API requests.
Scanned or poorly structured documents may have extraction limitations.
The chatbot is designed to answer questions related to the uploaded financial document.
This system is intended for financial decision support and does not replace professional accounting or financial advice.
🤝 Contributing

Contributions are welcome!

Please follow these steps:

Fork the repository.
Create a feature branch:
git checkout -b feature/new-feature
Make your changes.
Test the changes.
Commit your changes:
git add .
git commit -m "Add new feature"
Push the branch:
git push origin feature/new-feature
Open a Pull Request.
👩‍💻 Developer
<div align="center">
TANGELLA SAI RAMYA SRI

Final Year B.Tech — Artificial Intelligence & Machine Learning

Python Full Stack Developer | AI Enthusiast

<br>

📧 Email: ramyathangella434@gmail.com

🔗 LinkedIn: linkedin.com/in/ramyasritangella

💻 GitHub: github.com/Sairamya07

</div>
⭐ Support

If you found this project useful, consider giving the repository a ⭐ Star and sharing your feedback!

<div align="center"> <br> <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&size=20&pause=1000&color=2563EB&center=true&vCenter=true&width=600&lines=Thank+you+for+visiting+this+project!;Building+AI+for+Smarter+Financial+Insights;Financial+Document+Intelligence+for+SMEs" alt="Closing Animation" />

<br><br>

💰 Financial Document Intelligence Agent for SMEs

Built with AI • FastAPI • React • TypeScript

<br><br>

⭐ Star the repository if you find it useful!

</div> ```

