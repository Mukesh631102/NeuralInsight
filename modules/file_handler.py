import os
import pandas as pd
import logging
import csv
from fastapi import UploadFile

logger = logging.getLogger("NeuralInsight.FileHandler")

class ValidationResult:
    def __init__(self, valid: bool, error: str | None = None):
        self.valid = valid
        self.error = error

class FileHandler:
    SUPPORTED_FORMATS = [".csv", ".xlsx", ".xls"]
    MAX_FILE_SIZE_MB = int(os.getenv("MAX_UPLOAD_SIZE_MB", 50))

    @staticmethod
    async def validate_file(file: UploadFile) -> ValidationResult:
        if not file.filename:
            return ValidationResult(False, "Filename is missing.")
            
        ext = os.path.splitext(file.filename)[1].lower()
        if ext not in FileHandler.SUPPORTED_FORMATS:
            return ValidationResult(False, f"Unsupported format '{ext}'. Supported: {', '.join(FileHandler.SUPPORTED_FORMATS)}")
        
        # FastAPI's UploadFile has size attribute populated if Content-Length is sent, 
        # but it's safer to seek and check if size isn't reliable. 
        # We will trust the server max size config or streaming bounds here.
        if getattr(file, "size", 0) and file.size > FileHandler.MAX_FILE_SIZE_MB * 1024 * 1024:
            return ValidationResult(False, f"File size exceeds {FileHandler.MAX_FILE_SIZE_MB}MB limit.")
            
        return ValidationResult(True)

    @staticmethod
    def parse_file(file_path: str) -> pd.DataFrame:
        ext = os.path.splitext(file_path)[1].lower()
        try:
            if ext == ".csv":
                # Auto-detect delimiter and read
                with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                    sample = f.read(2048)
                    try:
                        dialect = csv.Sniffer().sniff(sample)
                        delimiter = dialect.delimiter
                    except Exception:
                        delimiter = ','
                df = pd.read_csv(file_path, sep=delimiter, encoding="utf-8", encoding_errors="replace", low_memory=False)
            elif ext == ".xlsx":
                df = pd.read_excel(file_path, engine="openpyxl")
            elif ext == ".xls":
                df = pd.read_excel(file_path, engine="xlrd")
            else:
                raise ValueError("Unsupported file format.")
        except Exception as e:
            logger.error(f"Failed to parse file: {str(e)}")
            raise ValueError(f"Failed to parse file data. Ensure it is not corrupted. Error: {str(e)}")
            
        # Clean up column names
        df.columns = df.columns.astype(str).str.strip().str.replace('\n', ' ').str.replace('\r', '')
        
        if df.empty or len(df.columns) == 0:
            raise ValueError("The uploaded file contains no data or columns.")
            
        return df

    @staticmethod
    def get_file_metadata(df: pd.DataFrame) -> dict:
        return {
            "rows": len(df),
            "columns": len(df.columns),
            "column_names": df.columns.tolist(),
            "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
            "missing_values": df.isnull().sum().to_dict(),
            "memory_usage_kb": float(df.memory_usage(deep=True).sum() / 1024)
        }
