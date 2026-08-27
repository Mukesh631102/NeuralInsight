import pandas as pd
import numpy as np
import logging
import math

logger = logging.getLogger("NeuralInsight.DataAnalyzer")


def _safe_val(v):
    """Convert numpy/pandas types to JSON-serializable Python types."""
    if v is None:
        return None
    if isinstance(v, (np.integer,)):
        return int(v)
    if isinstance(v, (np.floating,)):
        if math.isnan(v) or math.isinf(v):
            return 0
        return float(v)
    if isinstance(v, np.bool_):
        return bool(v)
    if isinstance(v, (np.ndarray,)):
        return v.tolist()
    if isinstance(v, pd.Timestamp):
        return str(v)
    return v


def _safe_dict(d: dict) -> dict:
    """Recursively convert all values in a dict to JSON-safe types."""
    out = {}
    for k, val in d.items():
        key = str(k) if not isinstance(k, str) else k
        if isinstance(val, dict):
            out[key] = _safe_dict(val)
        elif isinstance(val, list):
            out[key] = [_safe_val(x) for x in val]
        else:
            out[key] = _safe_val(val)
    return out


class DataAnalyzer:

    @staticmethod
    def clean_data(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
        """
        Cleans the dataframe efficiently using vectorized operations.
        Returns the cleaned dataframe and a cleaning report.
        """
        initial_rows = len(df)
        initial_cols = len(df.columns)
        report = {
            "initial_rows": initial_rows,
            "initial_cols": initial_cols,
            "dropped_columns": [],
            "duplicate_rows_removed": 0,
            "missing_values_imputed": {}
        }
        
        # Step 1: Drop columns where > 70% values are missing
        threshold = initial_rows * 0.3
        cols_before = set(df.columns)
        df_cleaned = df.dropna(axis=1, thresh=threshold).copy()
        cols_after = set(df_cleaned.columns)
        report["dropped_columns"] = list(cols_before - cols_after)

        # Step 2: Remove duplicate rows
        duplicates = df_cleaned.duplicated().sum()
        if duplicates > 0:
            df_cleaned.drop_duplicates(inplace=True)
            report["duplicate_rows_removed"] = int(duplicates)

        # Step 3: Parse dates (vectorized)
        date_keywords = ['date', 'time', 'year', 'timestamp', 'dob', 'created', 'updated']
        for col in df_cleaned.columns:
            if any(kw in col.lower() for kw in date_keywords):
                if df_cleaned[col].dtype == 'object':
                    try:
                        df_cleaned[col] = pd.to_datetime(df_cleaned[col], errors="coerce", format="mixed")
                    except Exception:
                        pass # fallback if parsing entirely fails

        # Step 4: Handle Missing Values
        numeric_cols = df_cleaned.select_dtypes(include='number').columns
        for col in numeric_cols:
            missing_count = int(df_cleaned[col].isna().sum())
            if missing_count > 0:
                median_val = df_cleaned[col].median()
                # If column is all NaNs, median_val is NaN
                fill_val = float(median_val) if pd.notna(median_val) else 0.0
                df_cleaned[col] = df_cleaned[col].fillna(fill_val)
                report["missing_values_imputed"][col] = {"count": missing_count, "method": "median", "value": fill_val}

        string_cols = df_cleaned.select_dtypes(include=['object', 'string', 'category']).columns
        for col in string_cols:
            missing_count = int(df_cleaned[col].isna().sum())
            if missing_count > 0:
                df_cleaned[col] = df_cleaned[col].fillna("Unknown")
                report["missing_values_imputed"][col] = {"count": missing_count, "method": "constant", "value": "Unknown"}

        # Step 5: String cleaning (whitespace)
        for col in string_cols:
            try:
                df_cleaned[col] = df_cleaned[col].str.strip()
            except AttributeError:
                pass

        # Step 6: Replace inf/-inf with NaN then 0 in numeric cols
        for col in df_cleaned.select_dtypes(include='number').columns:
            df_cleaned[col] = df_cleaned[col].replace([np.inf, -np.inf], np.nan).fillna(0)

        report["final_rows"] = len(df_cleaned)
        report["final_cols"] = len(df_cleaned.columns)
        return df_cleaned, report

    @staticmethod
    def profile_data(df: pd.DataFrame) -> dict:
        profile = {}
        for col in df.columns:
            dtype = df[col].dtype
            col_data = df[col].dropna()
            
            if pd.api.types.is_numeric_dtype(dtype):
                if len(col_data) > 0:
                    q1 = float(col_data.quantile(0.25))
                    q3 = float(col_data.quantile(0.75))
                    iqr = q3 - q1
                    outlier_mask = (col_data < (q1 - 1.5 * iqr)) | (col_data > (q3 + 1.5 * iqr))
                    outlier_count = int(outlier_mask.sum())
                    
                    std_val = col_data.std()
                    skew_val = col_data.skew()
                    
                    profile[col] = {
                        "type": "numeric",
                        "mean": float(col_data.mean()),
                        "median": float(col_data.median()),
                        "std": float(std_val) if pd.notna(std_val) else 0.0,
                        "min": float(col_data.min()),
                        "max": float(col_data.max()),
                        "q25": q1,
                        "q75": q3,
                        "skewness": float(skew_val) if pd.notna(skew_val) else 0.0,
                        "outlier_count": outlier_count
                    }
                else:
                    profile[col] = {"type": "numeric", "mean": 0, "median": 0, "std": 0, "min": 0, "max": 0, "q25": 0, "q75": 0, "skewness": 0, "outlier_count": 0}
            elif pd.api.types.is_datetime64_any_dtype(dtype):
                if len(col_data) > 0:
                    try:
                        most_common_year = int(col_data.dt.year.mode()[0])
                    except Exception:
                        most_common_year = None
                    profile[col] = {
                        "type": "datetime",
                        "min_date": str(col_data.min()),
                        "max_date": str(col_data.max()),
                        "date_range_days": int((col_data.max() - col_data.min()).days),
                        "most_common_year": most_common_year
                    }
                else:
                    profile[col] = {"type": "datetime", "min_date": None, "max_date": None, "date_range_days": 0, "most_common_year": None}
            else:
                unique_vals = int(col_data.nunique())
                total_vals = len(col_data)
                if total_vals > 0:
                    vc = col_data.value_counts().head(10)
                    # Convert value_counts to JSON-safe dict (keys to str, values to int)
                    vc_dict = {str(k): int(v) for k, v in vc.items()}
                    top_freq = int(vc.iloc[0]) if len(vc) > 0 else 0
                    top_val = str(col_data.mode()[0]) if len(col_data.mode()) > 0 else None
                    
                    profile[col] = {
                        "type": "categorical",
                        "unique_count": unique_vals,
                        "top_value": top_val,
                        "top_frequency": top_freq,
                        "value_counts": vc_dict,
                        "cardinality_ratio": round(float(unique_vals / total_vals), 4)
                    }
                else:
                    profile[col] = {"type": "categorical", "unique_count": 0, "top_value": None, "top_frequency": 0, "value_counts": {}, "cardinality_ratio": 0}
        return profile

    @staticmethod
    def detect_column_types(df: pd.DataFrame) -> dict:
        col_types = {}
        total_rows = len(df)
        if total_rows == 0:
            return {c: "text" for c in df.columns}
            
        for col in df.columns:
            dtype = df[col].dtype
            nunique = df[col].nunique()
            
            if pd.api.types.is_datetime64_any_dtype(dtype):
                col_types[col] = "datetime"
            elif pd.api.types.is_numeric_dtype(dtype):
                if pd.api.types.is_integer_dtype(dtype) and nunique <= 20:
                    col_types[col] = "numeric_discrete"
                elif nunique == 2:
                    col_types[col] = "boolean"
                elif col.lower() in ['id', 'index', 'row_id'] or (nunique == total_rows and pd.api.types.is_integer_dtype(dtype)):
                    col_types[col] = "identifier"
                else:
                    col_types[col] = "numeric_continuous"
            else:
                if nunique == 2:
                    col_types[col] = "boolean"
                elif nunique <= 20 or (nunique / total_rows) < 0.1:
                    col_types[col] = "categorical"
                elif nunique == total_rows:
                    col_types[col] = "identifier"
                else:
                    col_types[col] = "text"
                    
        return col_types

    @staticmethod
    def compute_correlations(df: pd.DataFrame) -> dict:
        numeric_cols = df.select_dtypes(include="number").columns
        if len(numeric_cols) >= 2:
            corr_matrix = df[numeric_cols].corr().round(3)
            corr_matrix = corr_matrix.fillna(0)
            # Convert to JSON-safe dict (keys and values)
            result = {}
            for col_name in corr_matrix.columns:
                result[str(col_name)] = {str(k): float(v) for k, v in corr_matrix[col_name].items()}
            return result
        return {}

    @staticmethod
    def detect_trends(df: pd.DataFrame) -> list:
        trends = []
        datetime_cols = df.select_dtypes(include=['datetime64']).columns
        numeric_cols = df.select_dtypes(include="number").columns
        
        for date_col in datetime_cols:
            for num_col in numeric_cols:
                try:
                    df_temp = df[[date_col, num_col]].dropna().copy()
                    if len(df_temp) == 0:
                        continue
                        
                    df_temp.set_index(date_col, inplace=True)
                    # Resample by month if enough data, else week
                    span = (df_temp.index.max() - df_temp.index.min()).days
                    if span > 180:
                        grouped = df_temp[num_col].resample('ME').mean().dropna()
                    else:
                        grouped = df_temp[num_col].resample('W').mean().dropna()
                        
                    if len(grouped) >= 4:
                        first_half = float(grouped.iloc[:len(grouped)//2].mean())
                        second_half = float(grouped.iloc[len(grouped)//2:].mean())
                        
                        if first_half > 0:
                            if second_half > first_half * 1.05:
                                trend = "INCREASING"
                            elif second_half < first_half * 0.95:
                                trend = "DECREASING"
                            else:
                                trend = "STABLE"
                                
                            pct_change = ((second_half - first_half) / first_half) * 100
                            trends.append({
                                "date_col": date_col,
                                "value_col": num_col,
                                "trend": trend,
                                "pct_change": round(pct_change, 2)
                            })
                except Exception as e:
                    logger.debug(f"Trend detection failed for {date_col} vs {num_col}: {e}")
        return trends
