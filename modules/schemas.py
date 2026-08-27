from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class DashboardResponse(BaseModel):
    session_id: str
    file_name: str
    rows: int
    columns: int
    template_detected: str
    insights_count: int
    charts_count: int
    status: str

class AIDashboardRequest(BaseModel):
    session_id: str
    prompt: str

class AskRequest(BaseModel):
    session_id: str
    question: str
    
class ExportRequest(BaseModel):
    session_id: str
    format: str # 'csv', 'excel', 'json'
    filters: Optional[Dict[str, str]] = None
    
class ReportRequest(BaseModel):
    session_id: str
    chart_images: Optional[Dict[str, str]] = None # chart_id -> base64
