import pandas as pd
import numpy as np
import math


def _json_safe(v):
    """Convert numpy/pandas scalar to JSON-serializable Python type."""
    if v is None:
        return None
    if isinstance(v, (np.integer,)):
        return int(v)
    if isinstance(v, (np.floating, float)):
        if math.isnan(v) or math.isinf(v):
            return 0
        return float(v)
    if isinstance(v, np.bool_):
        return bool(v)
    return v


def _safe_list(lst):
    """Convert a list of potentially numpy values to JSON-safe."""
    return [_json_safe(x) for x in lst]


class ChartBuilder:
    # Modern Enterprise Color Palette
    COLORS = ["#3b82f6", "#10b981", "#f59e0b", "#ef4444", "#8b5cf6",
              "#06b6d4", "#f97316", "#ec4899", "#14b8a6", "#6366f1",
              "#84cc16", "#eab308", "#d946ef", "#0ea5e9", "#22c55e"]

    @staticmethod
    def get_alpha_colors(opacity=0.4):
        rgba_colors = []
        for hex_color in ChartBuilder.COLORS:
            hex_color = hex_color.lstrip('#')
            r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            rgba_colors.append(f"rgba({r}, {g}, {b}, {opacity})")
        return rgba_colors

    @staticmethod
    def auto_select_charts(df: pd.DataFrame, column_types: dict) -> list:
        charts = []
        datetime_cols = [c for c, t in column_types.items() if t == "datetime"]
        numeric_cols = [c for c, t in column_types.items() if t in ["numeric_continuous", "numeric_discrete"]]
        categorical_cols = [c for c, t in column_types.items() if t == "categorical"]
        
        if df.empty:
            return charts

        # 1. Time Series & Area
        if datetime_cols and numeric_cols:
            date_col = datetime_cols[0]
            charts.append({
                "chart_id": "ts_line_1",
                "chart_type": "line",
                "title": f"Trend of {numeric_cols[0]}",
                "x_column": date_col,
                "y_column": numeric_cols[0],
                "aggregation": "mean",
            })
            if len(numeric_cols) > 1:
                charts.append({
                    "chart_id": "ts_area_1",
                    "chart_type": "area",
                    "title": f"Cumulative {numeric_cols[1]}",
                    "x_column": date_col,
                    "y_column": numeric_cols[1],
                    "aggregation": "sum",
                })

        # 2. Bar & Stacked Bar (Categorical vs Numeric)
        if categorical_cols and numeric_cols:
            cat_col = categorical_cols[0]
            num_col = numeric_cols[0]
            charts.append({
                "chart_id": "cat_bar_1",
                "chart_type": "bar",
                "title": f"{num_col} by {cat_col}",
                "x_column": cat_col,
                "y_column": num_col,
                "aggregation": "sum",
            })
            # If we have 2 categorical cols, we could do stacked bar
            if len(categorical_cols) > 1:
                charts.append({
                    "chart_id": "cat_stacked_1",
                    "chart_type": "stacked_bar",
                    "title": f"{num_col} by {cat_col} & {categorical_cols[1]}",
                    "x_column": cat_col,
                    "y_column": num_col,
                    "group_column": categorical_cols[1],
                    "aggregation": "sum",
                })

        # 3. Pie & Donut (Proportions)
        small_cat_cols = [c for c in categorical_cols if df[c].nunique() <= 7]
        if small_cat_cols:
            cat_col = small_cat_cols[0]
            charts.append({
                "chart_id": "prop_donut_1",
                "chart_type": "doughnut",
                "title": f"Share of {cat_col}",
                "x_column": cat_col,
                "y_column": None,
                "aggregation": "count",
            })
            if len(small_cat_cols) > 1 and len(numeric_cols) > 0:
                charts.append({
                    "chart_id": "prop_pie_1",
                    "chart_type": "pie",
                    "title": f"{numeric_cols[0]} Dist by {small_cat_cols[1]}",
                    "x_column": small_cat_cols[1],
                    "y_column": numeric_cols[0],
                    "aggregation": "sum",
                })

        # 4. Scatter & Bubble (Correlations)
        if len(numeric_cols) >= 2:
            charts.append({
                "chart_id": "scatter_1",
                "chart_type": "scatter",
                "title": f"{numeric_cols[0]} vs {numeric_cols[1]}",
                "x_column": numeric_cols[0],
                "y_column": numeric_cols[1],
                "aggregation": "raw",
            })
            if len(numeric_cols) >= 3:
                charts.append({
                    "chart_id": "bubble_1",
                    "chart_type": "bubble",
                    "title": f"{numeric_cols[0]} vs {numeric_cols[1]} (Size: {numeric_cols[2]})",
                    "x_column": numeric_cols[0],
                    "y_column": numeric_cols[1],
                    "r_column": numeric_cols[2], # radius
                    "aggregation": "raw",
                })

        # 5. Histogram & Boxplot (Distributions)
        continuous_cols = [c for c, t in column_types.items() if t == "numeric_continuous"]
        if continuous_cols:
            num_col = continuous_cols[0]
            charts.append({
                "chart_id": "hist_1",
                "chart_type": "histogram",
                "title": f"Distribution of {num_col}",
                "x_column": num_col,
                "y_column": None,
                "aggregation": "count",
            })

        # 6. Radar
        if categorical_cols and len(numeric_cols) >= 3:
            charts.append({
                "chart_id": "radar_1",
                "chart_type": "radar",
                "title": f"Multi-metric view by {categorical_cols[0]}",
                "x_column": categorical_cols[0],
                "y_columns": numeric_cols[:3],
                "aggregation": "mean",
            })
            
        # 7. Waterfall (Approximation via Bar chart config in frontend)
        if numeric_cols and datetime_cols:
             charts.append({
                "chart_id": "waterfall_1",
                "chart_type": "waterfall",
                "title": f"Variance of {numeric_cols[0]}",
                "x_column": datetime_cols[0],
                "y_column": numeric_cols[0],
                "aggregation": "sum",
            })
             
        # 8. Correlation Matrix (Heatmap)
        if len(numeric_cols) >= 3:
            charts.append({
                "chart_id": "heatmap_1",
                "chart_type": "heatmap", # frontend will render as specialized grid or chart
                "title": f"Correlation Matrix",
                "x_column": "ALL_NUMERIC",
                "y_column": "ALL_NUMERIC",
                "aggregation": "corr",
            })

        return charts[:12] # Limit to top 12 charts for performance and dashboard layout

    @staticmethod
    def prepare_chart_data(df: pd.DataFrame, chart_config: dict) -> dict:
        c_type = chart_config.get("chart_type", "bar")
        x_col = chart_config.get("x_column")
        y_col = chart_config.get("y_column")
        y_cols = chart_config.get("y_columns", [])
        agg = chart_config.get("aggregation", "sum")
        
        labels = []
        datasets = []
        
        # 1. TIME SERIES (Line, Area, Bar over time, Waterfall)
        if c_type in ["line", "area", "bar", "waterfall"] and x_col and y_col and x_col in df.columns:
            if pd.api.types.is_datetime64_any_dtype(df[x_col]):
                df_temp = df[[x_col, y_col]].dropna().copy()
                df_temp.set_index(x_col, inplace=True)
                
                # Dynamic resampling based on span
                span = (df_temp.index.max() - df_temp.index.min()).days
                resample_rule = 'ME' if span > 60 else ('W' if span > 14 else 'D')
                
                if agg == "sum": grouped = df_temp.resample(resample_rule).sum()
                elif agg == "mean": grouped = df_temp.resample(resample_rule).mean()
                else: grouped = df_temp.resample(resample_rule).count()
                
                grouped = grouped.dropna()
                labels = [d.strftime("%Y-%m-%d") for d in grouped.index]
                data_values = _safe_list(grouped[y_col].tolist())
                
                if c_type == "waterfall":
                    # Waterfall transforms data into running diffs
                    data_values = _safe_list(np.diff(data_values, prepend=0).tolist())
                    c_type = "bar" # Render as bar in Chart.js, custom plugin/logic in JS needed for true waterfall
                    
                datasets.append({
                    "label": y_col,
                    "data": data_values,
                    "backgroundColor": ChartBuilder.get_alpha_colors(0.3)[0],
                    "borderColor": ChartBuilder.COLORS[0],
                    "borderWidth": 2,
                    "fill": c_type == "area"
                })
                if c_type == "area": c_type = "line"
            else:
                # CATEGORICAL AGGREGATION
                if agg == "count":
                    grouped = df[x_col].value_counts().head(15)
                else:
                    grouped = df.groupby(x_col)[y_col].agg(agg if agg != "raw" else "sum").dropna().sort_values(ascending=False).head(15)
                
                labels = grouped.index.astype(str).tolist()
                data_values = _safe_list(grouped.tolist())
                datasets.append({
                    "label": y_col if y_col else "Count",
                    "data": data_values,
                    "backgroundColor": ChartBuilder.get_alpha_colors(0.8),
                    "borderColor": ChartBuilder.COLORS,
                    "borderWidth": 1
                })
                
        # 2. STACKED BAR
        elif c_type == "stacked_bar" and x_col and y_col and chart_config.get("group_column"):
            group_col = chart_config.get("group_column")
            if x_col in df.columns and y_col in df.columns and group_col in df.columns:
                grouped = df.groupby([x_col, group_col])[y_col].sum().unstack().fillna(0).head(15)
                labels = grouped.index.astype(str).tolist()
                for i, g_val in enumerate(grouped.columns):
                    datasets.append({
                        "label": str(g_val),
                        "data": _safe_list(grouped[g_val].tolist()),
                        "backgroundColor": ChartBuilder.COLORS[i % len(ChartBuilder.COLORS)]
                    })
            c_type = "bar"
            
        # 3. HISTOGRAM
        elif c_type == "histogram" and x_col and x_col in df.columns:
            hist, bin_edges = pd.cut(df[x_col].dropna(), bins=15, retbins=True)
            grouped = hist.value_counts().sort_index()
            labels = [f"{round(float(i.left), 1)} to {round(float(i.right), 1)}" for i in grouped.index]
            datasets.append({
                "label": "Frequency",
                "data": _safe_list(grouped.tolist()),
                "backgroundColor": ChartBuilder.COLORS[0],
                "borderWidth": 1
            })
            c_type = "bar" 
            
        # 4. PIE / DOUGHNUT
        elif c_type in ["pie", "doughnut"] and x_col and x_col in df.columns:
            if y_col and y_col in df.columns:
                grouped = df.groupby(x_col)[y_col].sum().dropna().sort_values(ascending=False).head(10)
            else:
                grouped = df[x_col].value_counts().head(10)
                
            labels = grouped.index.astype(str).tolist()
            datasets.append({
                "label": y_col if y_col else "Count",
                "data": _safe_list(grouped.tolist()),
                "backgroundColor": ChartBuilder.COLORS[:len(grouped)],
                "borderWidth": 1
            })
            
        # 5. SCATTER / BUBBLE
        elif c_type in ["scatter", "bubble"] and x_col and y_col and x_col in df.columns and y_col in df.columns:
            df_temp = df.dropna(subset=[x_col, y_col]).head(300)
            data_values = []
            
            r_col = chart_config.get("r_column")
            if c_type == "bubble" and r_col and r_col in df.columns:
                df_temp = df_temp.dropna(subset=[r_col])
                r_max = df_temp[r_col].max()
                r_min = df_temp[r_col].min()
                # Normalize radius between 5 and 25
                for _, row in df_temp.iterrows():
                    val = row[r_col]
                    r_norm = 5 + (20 * (float(val) - float(r_min)) / (float(r_max) - float(r_min))) if r_max > r_min else 10
                    data_values.append({"x": _json_safe(row[x_col]), "y": _json_safe(row[y_col]), "r": round(float(r_norm), 2)})
            else:
                c_type = "scatter"
                data_values = [{"x": _json_safe(row[x_col]), "y": _json_safe(row[y_col])} for _, row in df_temp.iterrows()]
                
            labels = []
            datasets.append({
                "label": f"{y_col} vs {x_col}",
                "data": data_values,
                "backgroundColor": ChartBuilder.get_alpha_colors(0.6)[0],
                "borderColor": ChartBuilder.COLORS[0]
            })

        # 6. RADAR
        elif c_type == "radar" and x_col and y_cols and x_col in df.columns:
            # group by x_col and mean the y_cols
            grouped = df.groupby(x_col)[y_cols].mean().dropna().head(6)
            labels = grouped.index.astype(str).tolist()
            for i, y_c in enumerate(y_cols):
                if y_c in grouped.columns:
                    datasets.append({
                        "label": y_c,
                        "data": grouped[y_c].tolist(),
                        "backgroundColor": ChartBuilder.get_alpha_colors(0.2)[i % len(ChartBuilder.COLORS)],
                        "borderColor": ChartBuilder.COLORS[i % len(ChartBuilder.COLORS)]
                    })

        # 7. HEATMAP (Correlation matrix proxy for frontend table/heatmap)
        elif c_type == "heatmap" and agg == "corr":
            numeric_cols = df.select_dtypes(include='number').columns.tolist()
            if len(numeric_cols) > 0:
                corr = df[numeric_cols].corr().fillna(0).round(2)
                labels = numeric_cols
                # We format this as a special dataset type that the frontend custom logic will handle
                # Convert correlation data to JSON-safe format
                corr_records = []
                for _, row in corr.iterrows():
                    corr_records.append({str(k): float(v) for k, v in row.items()})
                datasets = [{"label": "Correlation", "data": corr_records}]
                c_type = "matrix" # Custom type tag for frontend

        options = {
            "responsive": True,
            "maintainAspectRatio": False,
            "plugins": {
                "legend": {"display": c_type in ["pie", "doughnut", "radar", "line", "bar"]}, # Show legend for multi-dataset
                "title": {"display": False, "text": chart_config.get("title", "")},
                "tooltip": {"mode": "index", "intersect": False}
            }
        }
        
        # Stacked bar options
        if chart_config.get("chart_type") == "stacked_bar":
            options["scales"] = {
                "x": {"stacked": True},
                "y": {"stacked": True}
            }

        return {
            "type": c_type,
            "data": {
                "labels": labels,
                "datasets": datasets
            },
            "options": options,
            "title": chart_config.get("title", ""),
            "original_config": chart_config # Keep config for filtering re-runs
        }
