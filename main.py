import uuid
import os
import json
import logging
from datetime import datetime
from fastapi import FastAPI, UploadFile, File, HTTPException, Request, Depends, Body
import pandas as pd
import numpy as np
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.templating import Jinja2Templates

from modules.file_handler import FileHandler
from modules.data_analyzer import DataAnalyzer
from modules.insight_engine import InsightEngine
from modules.chart_builder import ChartBuilder
from modules.dashboard_generator import DashboardGenerator
from modules.report_generator import ReportGenerator
from modules.schemas import AIDashboardRequest, AskRequest, ExportRequest, ReportRequest

# Setup basic logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("NeuralInsight")

app = FastAPI(title="NeuralInsight Analytics Platform", description="Enterprise BI AI Platform", version="2.0.0")

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory session store for caching data
# In production, this should be Redis + S3/MinIO
sessions = {}

def get_session(session_id: str):
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found or expired.")
    return sessions[session_id]

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    logger.info(f"Uploading file: {file.filename}")
    
    # 1. Validate file
    validation = await FileHandler.validate_file(file)
    if not validation.valid:
        logger.error(f"Validation failed: {validation.error}")
        raise HTTPException(status_code=400, detail=validation.error)
        
    # 2. Save to uploads
    session_id = str(uuid.uuid4())
    file_path = f"uploads/{session_id}_{file.filename}"
    
    os.makedirs("uploads", exist_ok=True)
    try:
        with open(file_path, "wb") as f:
            f.write(await file.read())
    except Exception as e:
        logger.error(f"Error saving file: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to save uploaded file on server.")
        
    try:
        # 3. Parse to DataFrame
        logger.info("Parsing file...")
        df = FileHandler.parse_file(file_path)
        
        # 4. Clean data
        logger.info("Cleaning data...")
        df, cleaning_report = DataAnalyzer.clean_data(df)
        
        # 5. Profile data
        logger.info("Profiling data...")
        profile = DataAnalyzer.profile_data(df)
        
        # 6. Detect column types
        col_types = DataAnalyzer.detect_column_types(df)
        
        # 7. Compute correlations
        correlations = DataAnalyzer.compute_correlations(df)
        
        # 8. Detect trends
        trends = DataAnalyzer.detect_trends(df)
        
        # 9. Generate AI insights
        logger.info("Generating AI insights...")
        insights = InsightEngine.generate_insights(profile, col_types, correlations, trends)
        
        # 10. Auto-select charts
        logger.info("Building charts...")
        chart_configs = ChartBuilder.auto_select_charts(df, col_types)
        
        # 11. Prepare all chart data
        charts_data = []
        for cfg in chart_configs:
            try:
                charts_data.append(ChartBuilder.prepare_chart_data(df, cfg))
            except Exception as e:
                logger.warning(f"Skipping failed chart '{cfg.get('title', 'unknown')}': {e}")
        
        # 12. Detect template
        template_detected = DashboardGenerator.detect_template(df, col_types)
        
        # 13. Build dashboard
        dashboard = DashboardGenerator.build_dashboard(df, template_detected, charts_data, insights)
        
        # 14. Store in sessions
        sessions[session_id] = {
            "df": df,
            "profile": profile,
            "column_types": col_types,
            "insights": insights,
            "charts": charts_data,
            "chart_configs": chart_configs,  # Save original configs for filter re-runs
            "template": template_detected,
            "file_name": file.filename,
            "uploaded_at": datetime.now(),
            "dashboard_config": dashboard,
            "cleaning_report": cleaning_report,
            "chat_history": [] # Memory for AI Chat
        }
        
        return {
            "session_id": session_id,
            "file_name": file.filename,
            "rows": len(df),
            "columns": len(df.columns),
            "template_detected": template_detected,
            "insights_count": len(insights.get("key_insights", [])),
            "charts_count": len(charts_data),
            "status": "success"
        }
    except ValueError as ve:
        logger.error(f"Data value error: {str(ve)}")
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        logger.exception("Unexpected error during processing")
        raise HTTPException(status_code=500, detail=f"An error occurred while processing the file: {str(e)}")

@app.get("/api/dashboard/{session_id}")
async def get_dashboard(session_id: str):
    session = get_session(session_id)
    dashboard = session["dashboard_config"]
    dashboard["file_name"] = session["file_name"]
    dashboard["profile"] = session["profile"]
    dashboard["cleaning_report"] = session.get("cleaning_report", {})
    return JSONResponse(content=dashboard)

@app.get("/api/sample-data/{session_id}")
async def get_sample_data(session_id: str):
    """Return first 100 rows of the dataset as JSON for the Data Explorer tab."""
    session = get_session(session_id)
    df = session["df"]
    
    # Take first 100 rows and convert to records
    sample = df.head(100)
    columns = df.columns.tolist()
    
    # Convert to JSON-safe format
    records = []
    for _, row in sample.iterrows():
        record = {}
        for col in columns:
            val = row[col]
            if pd.isna(val):
                record[col] = None
            elif isinstance(val, (np.integer,)):
                record[col] = int(val)
            elif isinstance(val, (np.floating,)):
                record[col] = float(val)
            elif isinstance(val, pd.Timestamp):
                record[col] = str(val)
            else:
                record[col] = str(val) if not isinstance(val, (str, int, float, bool)) else val
        records.append(record)
    
    return JSONResponse(content={
        "columns": columns,
        "data": records,
        "total_rows": len(df),
        "shown_rows": len(records)
    })

@app.post("/api/ai-dashboard")
async def ai_dashboard(req: AIDashboardRequest):
    session = get_session(req.session_id)
    
    try:
        new_config = InsightEngine.generate_ai_dashboard(req.prompt, session["profile"], session["column_types"])
        
        charts_data = []
        for chart_cfg in new_config.get("charts", []):
            try:
                charts_data.append(ChartBuilder.prepare_chart_data(session["df"], chart_cfg))
            except Exception as e:
                logger.warning(f"Skipping failed AI chart: {e}")
                
        template_id = DashboardGenerator.detect_template(session["df"], session["column_types"])
        new_dashboard = DashboardGenerator.build_dashboard(session["df"], template_id, charts_data, session["insights"])
        
        session["dashboard_config"] = new_dashboard
        return JSONResponse(content=new_dashboard)
    except Exception as e:
        logger.error(f"AI Dashboard generation failed: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate AI dashboard.")

@app.post("/api/report")
async def get_report(req: ReportRequest):
    session = get_session(req.session_id)
    
    try:
        pdf_bytes = ReportGenerator.generate_pdf(
            df_profile=session["profile"], 
            insights=session["insights"], 
            chart_images=req.chart_images or {},
            template_name=DashboardGenerator.TEMPLATES.get(session["template"], {}).get("name", "Custom"),
            cleaning_report=session.get("cleaning_report", {})
        )
        
        file_path = f"uploads/report_{req.session_id}.pdf"
        with open(file_path, "wb") as f:
            f.write(pdf_bytes)
            
        return FileResponse(
            path=file_path, 
            media_type='application/pdf', 
            filename=f"NeuralInsight_Report_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"
        )
    except Exception as e:
        logger.exception("PDF generation failed")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/export")
async def export_data(req: ExportRequest):
    session = get_session(req.session_id)
    df = session["df"].copy()
    
    # Apply filters if any
    if req.filters:
        for col, val in req.filters.items():
            if val and str(val).lower() != "all" and col in df.columns:
                try:
                    if pd.api.types.is_numeric_dtype(df[col]):
                        df = df[df[col] == float(val)]
                    else:
                        df = df[df[col].astype(str) == str(val)]
                except Exception:
                    pass
                    
    try:
        # Use Windows-compatible timestamp format
        ts = datetime.now().strftime('%Y%m%d%H%M%S')
        file_path = f"uploads/export_{req.session_id}_{ts}"
        if req.format == 'csv':
            file_path += ".csv"
            df.to_csv(file_path, index=False)
            media_type = "text/csv"
        elif req.format == 'excel':
            file_path += ".xlsx"
            df.to_excel(file_path, index=False)
            media_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        elif req.format == 'json':
            file_path += ".json"
            df.to_json(file_path, orient="records", date_format="iso")
            media_type = "application/json"
        else:
            raise HTTPException(status_code=400, detail="Unsupported export format.")
            
        return FileResponse(path=file_path, media_type=media_type, filename=os.path.basename(file_path))
    except Exception as e:
        logger.error(f"Export failed: {e}")
        raise HTTPException(status_code=500, detail="Failed to export data.")

@app.post("/api/ask")
async def ask_question(req: AskRequest):
    session = get_session(req.session_id)
    
    sample_data = session["df"].head(20).to_dict(orient="records")
    # Convert numpy types in sample_data to JSON-safe
    safe_sample = []
    for row in sample_data:
        safe_row = {}
        for k, v in row.items():
            if isinstance(v, (np.integer,)):
                safe_row[k] = int(v)
            elif isinstance(v, (np.floating,)):
                safe_row[k] = float(v)
            elif isinstance(v, pd.Timestamp):
                safe_row[k] = str(v)
            elif pd.isna(v) if not isinstance(v, str) else False:
                safe_row[k] = None
            else:
                safe_row[k] = v
        safe_sample.append(safe_row)
    
    history = session.get("chat_history", [])
    
    try:
        answer = InsightEngine.answer_data_question(req.question, session["profile"], safe_sample, history)
        
        # Save to memory
        session["chat_history"].append({"role": "user", "content": req.question})
        session["chat_history"].append({"role": "assistant", "content": answer})
        
        # Keep history bounded
        if len(session["chat_history"]) > 10:
            session["chat_history"] = session["chat_history"][-10:]
            
        return {"answer": answer}
    except Exception as e:
        logger.error(f"Chat failed: {e}")
        raise HTTPException(status_code=500, detail="The AI Assistant encountered an error.")

@app.post("/api/filter/{session_id}")
async def filter_dashboard(session_id: str, request: Request):
    # Expects JSON body with multiple filters: {"Region": "North", "Category": "Tech"}
    session = get_session(session_id)
    df = session["df"]
    
    try:
        filters = await request.json()
    except Exception:
        filters = {}
        
    filtered_df = df.copy()
    
    for col, value in filters.items():
        if value and str(value).lower() != "all" and col in df.columns:
            try:
                # Handle numeric vs string correctly
                if pd.api.types.is_numeric_dtype(df[col]):
                    filtered_df = filtered_df[filtered_df[col] == float(value)]
                else:
                    filtered_df = filtered_df[filtered_df[col].astype(str) == str(value)]
            except Exception as e:
                logger.warning(f"Failed to apply filter {col}={value}: {e}")
            
    # Recompute KPIs based on new filtered df
    template_id = session.get("template", "general")
    numeric_cols = filtered_df.select_dtypes(include='number').columns.tolist()
    new_kpis = DashboardGenerator.compute_kpis(filtered_df, template_id, numeric_cols)
    
    # Re-run chart building on filtered data using saved column types
    col_types = session.get("column_types", {})
    chart_configs = ChartBuilder.auto_select_charts(filtered_df, col_types)
    charts_data = []
    for cfg in chart_configs:
        try:
            charts_data.append(ChartBuilder.prepare_chart_data(filtered_df, cfg))
        except Exception as e:
            logger.warning(f"Skipping failed filter chart: {e}")
    
    return JSONResponse(content={"charts": charts_data, "kpis": new_kpis})

@app.get("/dashboard/{session_id}", response_class=HTMLResponse)
async def dashboard_page(request: Request, session_id: str):
    return templates.TemplateResponse("dashboard.html", {"request": request, "session_id": session_id})
