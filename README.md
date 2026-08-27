# NeuralInsight Analytics Platform 🚀

[![Python Version](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104.1-009688.svg)](https://fastapi.tiangolo.com/)
[![Groq AI Engine](https://img.shields.io/badge/Groq_AI-Qwen%20%2F%20Llama-orange.svg)](https://groq.com/)
[![Chart.js](https://img.shields.io/badge/Visualization-Chart.js-FF6384.svg)](https://www.chartjs.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Repository](https://img.shields.io/badge/GitHub-Mukesh631102%2FNeuralInsight-181717?logo=github)](https://github.com/Mukesh631102/NeuralInsight)

**NeuralInsight** is an enterprise-grade Business Intelligence (BI) and AI-driven Analytics Platform. Built with **FastAPI**, **Pandas**, **Chart.js**, and **Groq LLM Acceleration**, NeuralInsight transforms raw structured datasets (CSV/Excel) into interactive visual dashboards, executive summary reports, and actionable AI insights in seconds.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    subgraph Client ["Frontend Layer (Browser)"]
        UI["Modern Responsive UI (Tailwind CSS + HTML5)"]
        CB["Chart.js Interactive Rendering Engine"]
        ConciergeUI["NeuralInsight AI Concierge (Chat)"]
        ExpUI["Multi-Format Export & PDF Report Downloader"]
    end

    subgraph API ["API & Controller Layer (FastAPI)"]
        Router["FastAPI App Server (main.py)"]
        SessionStore["In-Memory Session Engine"]
    end

    subgraph Pipeline ["Analytics & AI Processing Core"]
        FH["FileHandler (Validation & Parsing)"]
        DA["DataAnalyzer (ETL, Cleaning & Profiling)"]
        CG["ChartBuilder (Auto Aggregation & Specs)"]
        DG["DashboardGenerator (Heuristic Layouts & KPIs)"]
        IE["InsightEngine (Groq LLM / Statistical Fallback)"]
        RG["ReportGenerator (ReportLab PDF Engine)"]
    end

    UI -->|1. File Upload| Router
    Router --> FH
    FH -->|Clean DataFrame| DA
    DA -->|Profile & Correlations| IE
    DA -->|Column Types| CG
    CG --> DG
    IE --> DG
    DG -->|Session Storage| SessionStore
    SessionStore -->|JSON Payload| UI
    UI -->|Render Dashboard| CB
    ConciergeUI -->|Post Question| Router
    Router -->|Query Context| IE
    ExpUI -->|Request PDF / Export| Router
    Router --> RG
```

### Architecture Workflow
1. **Ingestion & Validation**: Files are checked for format, size, header integrity, and missing values.
2. **Vectorized Pipeline**: Pandas cleans numeric NaN/Infs, imputes medians, standardizes strings, and calculates distribution profiles (quantiles, skewness, outliers, correlations).
3. **Adaptive Chart Builder**: Auto-selects optimum chart configurations (Bar, Line, Pie, Doughnut, Scatter, Bubble, Heatmap) based on column types and cardinalities.
4. **Groq AI Acceleration**: Uses Groq LLMs (`qwen/qwen3.8-27b`, `openai/gpt-oss-20b`) for rapid executive summaries, key driver detection, and conversational Q&A.
5. **Statistical Fallback Core**: Ensures 100% platform availability even during external API downtime by falling back to mathematical heuristic analysis.

---

## ✨ Key Features

- **⚡ Instant Dataset Processing**: Ingests and cleans multi-thousand row datasets in milliseconds.
- **📊 Automated BI Dashboards**: Automatically categorizes datasets into E-Commerce, Financial, HR, Executive, or General templates with dynamic KPIs.
- **🤖 Executive AI Insights**: Generates high-level summaries, key operational trends, outlier alerts, and strategic recommendations.
- **💬 NeuralInsight Concierge**: Natural language chat interface allowing users to converse directly with their data.
- **🎛️ Real-time Interactive Filtering**: Multivariable filter bar that dynamically updates charts and KPIs without full page reloads.
- **📄 Executive PDF Report Generation**: Generates publication-ready PDF analytics briefs featuring embedded dynamic charts and data quality audits.
- **📥 Multi-Format Data Export**: Export processed and filtered datasets instantly to CSV, Excel, or JSON.

---

## 🛠️ Technology Stack

| Domain | Technologies Used |
| :--- | :--- |
| **Backend Engine** | Python 3.10+, FastAPI, Uvicorn |
| **Data Science & ETL** | Pandas, NumPy, SciPy, OpenPyXL |
| **AI & LLM Integration** | Groq API (`qwen/qwen3.8-27b`, `openai/gpt-oss-20b`), Python-Dotenv |
| **PDF Generation** | ReportLab, Pillow |
| **Frontend UI** | HTML5, Tailwind CSS, Vanilla JS, FontAwesome |
| **Data Visualization** | Chart.js v4.4 |

---

## 📁 Repository Structure

```
NeuralInsight/
│
├── main.py                   # FastAPI Application Entrypoint & API Routes
├── requirements.txt          # Python Dependency Specifications
├── .env.example              # Template Environment Configuration
├── .gitignore                # Git Exclusions
├── LICENSE                   # MIT Open Source License
├── README.md                 # System Documentation & Guide
│
├── modules/                  # Core Modular Backend Pipeline
│   ├── __init__.py
│   ├── file_handler.py       # File Ingestion, Validation & Parsing
│   ├── data_analyzer.py      # Cleaning, Profiling & Correlation Engine
│   ├── chart_builder.py     # Chart Config Builder & Data Transformer
│   ├── dashboard_generator.py # Template Selection & KPI Computation
│   ├── insight_engine.py     # Groq AI Model Handler & Statistical Insights
│   ├── report_generator.py   # PDF Report Generation Pipeline
│   └── schemas.py            # Pydantic Schemas & Data Contracts
│
├── static/                   # Static Frontend Assets
│   ├── css/                  # Styling (main.css, dashboard.css, animations.css)
│   └── js/                   # Frontend Logic (dashboard.js, upload.js, theme.js)
│
├── templates/                # Jinja2 Templates
│   ├── index.html            # Landing & Dataset Upload Interface
│   └── dashboard.html        # Main BI Dashboard & AI Concierge Interface
│
└── uploads/                  # Temporary Storage Directory for Session Datasets
```

---

## 🚀 Quick Start & Installation

### Prerequisites
- Python 3.10 or higher
- Git
- A Groq API Key (Obtain from [Groq Console](https://console.groq.com/))

### 1. Clone the Repository
```bash
git clone https://github.com/Mukesh631102/NeuralInsight.git
cd NeuralInsight
```

### 2. Create and Activate Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Copy `.env.example` to `.env` and add your Groq API Key:
```bash
cp .env.example .env
```
Edit `.env`:
```env
GROQ_API_KEY=your_actual_groq_api_key_here
GROQ_MODEL=qwen/qwen3.8-27b
```

### 5. Launch the Server
```bash
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```
Open your browser at **http://127.0.0.1:8000** to view the application!

---

## 📡 API Endpoint Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Renders the home dataset upload page. |
| `POST` | `/api/upload` | Uploads, cleans, profiles dataset, and initializes session. |
| `GET` | `/api/dashboard/{session_id}` | Retrieves generated dashboard configuration & metadata. |
| `GET` | `/api/sample-data/{session_id}` | Retrieves first 100 sample records for data explorer. |
| `POST` | `/api/filter/{session_id}` | Filters session dataset and recalculates KPIs & charts. |
| `POST` | `/api/ai-dashboard` | Regenerates custom dashboard based on user natural language prompt. |
| `POST` | `/api/ask` | Queries NeuralInsight AI Concierge about session data. |
| `POST` | `/api/report` | Generates downloadable executive PDF report. |
| `POST` | `/api/export` | Exports processed session data to CSV, Excel, or JSON. |

---

## 🤝 Contributing

Contributions are welcome! If you'd like to improve NeuralInsight:
1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📜 License

Distributed under the MIT License. See [`LICENSE`](LICENSE) for details.

---

### 👨‍💻 Developed by [Mukesh](https://github.com/Mukesh631102)
*For questions, issues, or feedback, please open an issue in the [GitHub Repository](https://github.com/Mukesh631102/NeuralInsight).*
