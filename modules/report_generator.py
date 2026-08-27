import io
import datetime
import base64
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.lib.units import inch

class ReportGenerator:

    @staticmethod
    def _create_cover(elements, template_name, styles):
        style_title = ParagraphStyle('TitleStyle', parent=styles['Heading1'], fontSize=28, textColor=HexColor("#1e3a8a"), spaceAfter=20, alignment=1)
        style_sub = ParagraphStyle('SubStyle', parent=styles['Heading2'], fontSize=16, textColor=HexColor("#3b82f6"), spaceAfter=40, alignment=1)
        style_date = ParagraphStyle('DateStyle', parent=styles['Normal'], fontSize=12, textColor=HexColor("#64748b"), alignment=1)
        
        elements.append(Spacer(1, 150))
        elements.append(Paragraph("Intelligence Report", style_title))
        elements.append(Paragraph(f"{template_name} Dashboard Analysis", style_sub))
        elements.append(Spacer(1, 100))
        elements.append(Paragraph(f"Generated on {datetime.datetime.now().strftime('%B %d, %Y at %H:%M')}", style_date))
        elements.append(Paragraph("NeuralInsight Enterprise Platform", style_date))
        elements.append(PageBreak())

    @staticmethod
    def _create_executive_summary(elements, insights, cleaning_report, styles):
        h2 = ParagraphStyle('H2', parent=styles['Heading2'], fontSize=18, textColor=HexColor("#0f172a"), spaceAfter=15)
        body = ParagraphStyle('Body', parent=styles['Normal'], fontSize=11, textColor=HexColor("#334155"), spaceAfter=12, leading=16)
        
        elements.append(Paragraph("Executive Summary", h2))
        elements.append(Paragraph(insights.get("summary", "No summary available."), body))
        elements.append(Spacer(1, 20))
        
        # Data Quality Box
        dq = insights.get("data_quality_score", 0)
        elements.append(Paragraph(f"<b>Data Quality Score:</b> {dq}/100", body))
        if cleaning_report:
            elements.append(Paragraph(f"<b>Records Analyzed:</b> {cleaning_report.get('final_rows', 0):,}", body))
            elements.append(Paragraph(f"<b>Missing Values Imputed:</b> {len(cleaning_report.get('missing_values_imputed', {}))}", body))
            elements.append(Paragraph(f"<b>Duplicates Removed:</b> {cleaning_report.get('duplicate_rows_removed', 0):,}", body))
            
        elements.append(PageBreak())

    @staticmethod
    def _create_insights(elements, insights, styles):
        h2 = ParagraphStyle('H2', parent=styles['Heading2'], fontSize=18, textColor=HexColor("#0f172a"), spaceAfter=15)
        h3 = ParagraphStyle('H3', parent=styles['Heading3'], fontSize=14, textColor=HexColor("#1e40af"), spaceAfter=10)
        body = ParagraphStyle('Body', parent=styles['Normal'], fontSize=11, textColor=HexColor("#334155"), spaceAfter=12, leading=16)
        
        elements.append(Paragraph("Key Discoveries & Anomalies", h2))
        for item in insights.get("key_insights", []):
            icon = item.get('icon', '📌')
            # ReportLab standard fonts don't support all emojis, strip them or use text
            elements.append(Paragraph(f"<b>{item.get('title', 'Insight')}</b>", h3))
            elements.append(Paragraph(item.get("description", ""), body))
            elements.append(Spacer(1, 10))
            
        elements.append(Spacer(1, 20))
        elements.append(Paragraph("Strategic Recommendations", h2))
        for idx, rec in enumerate(insights.get("recommendations", [])):
            elements.append(Paragraph(f"<b>{idx+1}.</b> {rec}", body))
            
        elements.append(PageBreak())

    @staticmethod
    def _create_charts(elements, chart_images, styles):
        h2 = ParagraphStyle('H2', parent=styles['Heading2'], fontSize=18, textColor=HexColor("#0f172a"), spaceAfter=15)
        elements.append(Paragraph("Visualizations", h2))
        
        for chart_id, b64_str in chart_images.items():
            if "," in b64_str:
                b64_str = b64_str.split(",")[1]
            try:
                img_data = base64.b64decode(b64_str)
                img_buffer = io.BytesIO(img_data)
                img = RLImage(img_buffer, width=6*inch, height=3.5*inch)
                elements.append(img)
                elements.append(Spacer(1, 20))
            except Exception as e:
                pass
                
        elements.append(PageBreak())

    @staticmethod
    def generate_pdf(df_profile: dict, insights: dict, chart_images: dict, template_name: str, cleaning_report: dict = None) -> bytes:
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
        styles = getSampleStyleSheet()
        elements = []
        
        ReportGenerator._create_cover(elements, template_name, styles)
        ReportGenerator._create_executive_summary(elements, insights, cleaning_report, styles)
        ReportGenerator._create_insights(elements, insights, styles)
        if chart_images:
            ReportGenerator._create_charts(elements, chart_images, styles)
            
        # Appendix
        h2 = ParagraphStyle('H2', parent=styles['Heading2'], fontSize=18, textColor=HexColor("#0f172a"), spaceAfter=15)
        body = ParagraphStyle('Body', parent=styles['Normal'], fontSize=9, textColor=HexColor("#64748b"))
        elements.append(Paragraph("Appendix", h2))
        elements.append(Paragraph("This report was automatically compiled by NeuralInsight. Data is processed confidentially and deleted upon session termination.", body))
        
        doc.build(elements)
        buffer.seek(0)
        return buffer.getvalue()
