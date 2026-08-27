import pandas as pd
from typing import List, Dict

class DashboardGenerator:
    TEMPLATES = {
        "sales": {"name": "Sales & Revenue", "icon": "💰", "color_theme": "green", "keywords": ["revenue", "sales", "price", "amount", "order", "discount"]},
        "finance": {"name": "Financial Health", "icon": "📊", "color_theme": "blue", "keywords": ["expense", "profit", "budget", "cost", "tax", "margin", "ebitda", "cashflow"]},
        "hr": {"name": "Human Resources", "icon": "👥", "color_theme": "purple", "keywords": ["employee", "salary", "department", "hr", "attrition", "hire", "leave", "performance"]},
        "marketing": {"name": "Marketing ROI", "icon": "📣", "color_theme": "orange", "keywords": ["campaign", "lead", "conversion", "click", "cpc", "impression", "roas"]},
        "healthcare": {"name": "Healthcare Analytics", "icon": "🏥", "color_theme": "red", "keywords": ["patient", "diagnosis", "treatment", "hospital", "doctor", "blood", "heart", "medical"]},
        "retail": {"name": "Retail Performance", "icon": "🛍️", "color_theme": "pink", "keywords": ["store", "pos", "merchandise", "mall", "checkout", "retail", "brand"]},
        "operations": {"name": "Operations Metrics", "icon": "⚙️", "color_theme": "gray", "keywords": ["downtime", "efficiency", "defect", "maintenance", "shift", "machine", "production"]},
        "manufacturing": {"name": "Manufacturing", "icon": "🏭", "color_theme": "yellow", "keywords": ["factory", "yield", "scrap", "material", "labor", "assembly"]},
        "education": {"name": "Education Analytics", "icon": "🎓", "color_theme": "indigo", "keywords": ["student", "grade", "score", "attendance", "course", "teacher", "school", "enrollment"]},
        "logistics": {"name": "Logistics & Supply", "icon": "🚚", "color_theme": "teal", "keywords": ["shipment", "freight", "delivery", "transit", "vehicle", "route", "carrier"]},
        "inventory": {"name": "Inventory Management", "icon": "📦", "color_theme": "cyan", "keywords": ["stock", "sku", "warehouse", "reorder", "quantity", "inventory"]},
        "crm": {"name": "Customer Relationship", "icon": "🤝", "color_theme": "emerald", "keywords": ["customer", "churn", "satisfaction", "nps", "loyalty", "ticket", "support"]},
        "general": {"name": "General Analytics", "icon": "📈", "color_theme": "slate", "keywords": []}
    }

    @staticmethod
    def detect_template(df: pd.DataFrame, column_types: dict) -> str:
        cols_lower = " ".join(df.columns).lower()
        
        best_match = "general"
        highest_score = 0
        
        for key, config in DashboardGenerator.TEMPLATES.items():
            if key == "general": continue
            score = sum(1 for kw in config["keywords"] if kw in cols_lower)
            if score > highest_score:
                highest_score = score
                best_match = key
                
        return best_match

    @staticmethod
    def compute_kpis(df: pd.DataFrame, template_id: str, numeric_cols: list) -> list:
        kpis = []
        
        # 1. Row count (Volume)
        kpis.append({"label": "Total Records", "value": f"{len(df):,}", "color": "blue"})
        
        # 2. Main Numeric Sum / Avg
        if numeric_cols:
            # try to find a primary numeric col (e.g. sales, revenue, cost, amount, etc)
            primary_col = numeric_cols[0]
            for col in numeric_cols:
                if any(kw in col.lower() for kw in ['total', 'amount', 'sales', 'revenue', 'cost', 'price', 'profit']):
                    primary_col = col
                    break
            
            total_sum = float(df[primary_col].sum())
            avg_val = float(df[primary_col].mean())
            
            if "profit" in primary_col.lower() or "revenue" in primary_col.lower() or "sales" in primary_col.lower():
                kpis.append({"label": f"Total {primary_col}", "value": f"${total_sum:,.2f}", "color": "green"})
                kpis.append({"label": f"Avg {primary_col}", "value": f"${avg_val:,.2f}", "color": "emerald"})
            elif "cost" in primary_col.lower() or "expense" in primary_col.lower():
                kpis.append({"label": f"Total {primary_col}", "value": f"${total_sum:,.2f}", "color": "red"})
                kpis.append({"label": f"Avg {primary_col}", "value": f"${avg_val:,.2f}", "color": "orange"})
            else:
                kpis.append({"label": f"Sum of {primary_col}", "value": f"{total_sum:,.2f}", "color": "purple"})
                kpis.append({"label": f"Avg {primary_col}", "value": f"{avg_val:,.2f}", "color": "indigo"})
                
        # 3. Categorical distinct count or Date Range
        cat_cols = df.select_dtypes(include=['object', 'category']).columns
        if len(cat_cols) > 0:
            top_cat = cat_cols[0]
            for col in cat_cols:
                if any(kw in col.lower() for kw in ['category', 'type', 'status', 'region', 'department']):
                    top_cat = col
                    break
            distinct_count = int(df[top_cat].nunique())
            kpis.append({"label": f"Unique {top_cat}s", "value": f"{distinct_count:,}", "color": "cyan"})
            
        date_cols = df.select_dtypes(include=['datetime64']).columns
        if len(date_cols) > 0 and len(kpis) < 4:
            date_range = int((df[date_cols[0]].max() - df[date_cols[0]].min()).days)
            kpis.append({"label": "Date Range (Days)", "value": f"{date_range:,}", "color": "teal"})
            
        # Fill missing up to 4
        while len(kpis) < 4:
            kpis.append({"label": "N/A", "value": "-", "color": "gray"})
            
        return kpis[:4]

    @staticmethod
    def build_dashboard(df: pd.DataFrame, template_id: str, charts_data: list, insights: dict) -> dict:
        template = DashboardGenerator.TEMPLATES.get(template_id, DashboardGenerator.TEMPLATES["general"])
        
        # Build Filters (Dynamic)
        filters = {}
        for col in df.select_dtypes(include=['object', 'category', 'string']).columns:
            if df[col].nunique() <= 50: # Increased distinct threshold for enterprise
                vals = df[col].dropna().unique().tolist()
                # Ensure all values are JSON-serializable strings
                filters[col] = sorted([str(v) for v in vals])
                
        numeric_cols = df.select_dtypes(include='number').columns.tolist()
        kpis = DashboardGenerator.compute_kpis(df, template_id, numeric_cols)
        
        return {
            "template": template_id,
            "theme_color": template["color_theme"],
            "kpis": kpis,
            "charts": charts_data,
            "insights": insights,
            "filters": filters
        }
