"""HTML report generation."""

import json
from pathlib import Path
from typing import Dict, Any
from jinja2 import Environment, FileSystemLoader, select_autoescape
import plotly.graph_objects as go
import plotly.express as px
from ..models.message import AnalysisResult


class ReportGenerator:
    """Generates HTML reports from analysis results."""
    
    def __init__(self):
        """Initialize report generator with Jinja2 environment."""
        template_dir = Path(__file__).parent / "templates"
        self.env = Environment(
            loader=FileSystemLoader(str(template_dir)),
            autoescape=select_autoescape(['html', 'xml'])
        )
        
    def generate(self, result: AnalysisResult, output_path: Path) -> Path:
        """
        Generate HTML report from analysis results.
        
        Args:
            result: Analysis results
            output_path: Path to save HTML file
            
        Returns:
            Path to generated HTML file
        """
        # Generate all charts
        charts = self._generate_charts(result)
        
        # Render template
        template = self.env.get_template("dashboard.html")
        html = template.render(
            stats=result.to_dict(),
            charts=charts
        )
        
        # Write to file
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(html)
        
        return output_path
        
    def _generate_charts(self, result: AnalysisResult) -> Dict[str, str]:
        """
        Generate all Plotly charts as HTML divs.
        
        Args:
            result: Analysis results
            
        Returns:
            Dict mapping chart names to HTML strings
        """
        charts = {}
        
        # 1. Daily message timeline
        charts['daily_timeline'] = self._create_daily_timeline(result.daily_data)
        
        # 2. Messages by hour
        charts['hourly_distribution'] = self._create_hourly_distribution(
            result.temporal_stats.messages_by_hour
        )
        
        # 3. Messages by day of week
        charts['day_of_week'] = self._create_day_of_week_chart(
            result.temporal_stats.messages_by_day_of_week
        )
        
        # 4. Top contacts bar chart
        charts['top_contacts'] = self._create_top_contacts_chart(result.top_contacts[:10])
        
        # 5. Hourly heatmap
        charts['hourly_heatmap'] = self._create_hourly_heatmap(result.hourly_heatmap_data)
        
        # 6. Sent vs Received pie chart
        charts['sent_received_pie'] = self._create_sent_received_pie(
            result.total_sent, 
            result.total_received
        )
        
        return charts
        
    def _create_daily_timeline(self, daily_data: list) -> str:
        """Create daily message timeline chart."""
        if not daily_data:
            return self._empty_chart("No data available")
            
        dates = [d['date'] for d in daily_data]
        totals = [d['total'] for d in daily_data]
        sent = [d['sent'] for d in daily_data]
        received = [d['received'] for d in daily_data]
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=dates, y=totals, name='Total',
            line=dict(color='#6366f1', width=2),
            fill='tozeroy', fillcolor='rgba(99, 102, 241, 0.1)'
        ))
        
        fig.add_trace(go.Scatter(
            x=dates, y=sent, name='Sent',
            line=dict(color='#10b981', width=1.5),
            visible='legendonly'
        ))
        
        fig.add_trace(go.Scatter(
            x=dates, y=received, name='Received',
            line=dict(color='#f59e0b', width=1.5),
            visible='legendonly'
        ))
        
        fig.update_layout(
            title='Messages Over Time',
            xaxis_title='Date',
            yaxis_title='Messages',
            hovermode='x unified',
            template='plotly_white',
            height=400
        )
        
        return fig.to_html(include_plotlyjs='cdn', div_id='daily_timeline', config={'displayModeBar': False})
        
    def _create_hourly_distribution(self, hourly_data: dict) -> str:
        """Create hourly distribution bar chart."""
        if not hourly_data:
            return self._empty_chart("No data available")
            
        hours = list(range(24))
        counts = [hourly_data.get(h, 0) for h in hours]
        hour_labels = [f"{h:02d}:00" for h in hours]
        
        fig = go.Figure(data=[
            go.Bar(
                x=hour_labels,
                y=counts,
                marker_color='#8b5cf6',
                hovertemplate='%{x}<br>%{y} messages<extra></extra>'
            )
        ])
        
        fig.update_layout(
            title='Messages by Hour of Day',
            xaxis_title='Hour',
            yaxis_title='Messages',
            template='plotly_white',
            height=350
        )
        
        return fig.to_html(include_plotlyjs='cdn', div_id='hourly_dist', config={'displayModeBar': False})
        
    def _create_day_of_week_chart(self, day_data: dict) -> str:
        """Create day of week bar chart."""
        if not day_data:
            return self._empty_chart("No data available")
            
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        counts = [day_data.get(day, 0) for day in days]
        
        colors = ['#ef4444', '#f97316', '#f59e0b', '#84cc16', '#10b981', '#06b6d4', '#6366f1']
        
        fig = go.Figure(data=[
            go.Bar(
                x=days,
                y=counts,
                marker_color=colors,
                hovertemplate='%{x}<br>%{y} messages<extra></extra>'
            )
        ])
        
        fig.update_layout(
            title='Messages by Day of Week',
            xaxis_title='Day',
            yaxis_title='Messages',
            template='plotly_white',
            height=350
        )
        
        return fig.to_html(include_plotlyjs='cdn', div_id='day_of_week', config={'displayModeBar': False})
        
    def _create_top_contacts_chart(self, top_contacts: list) -> str:
        """Create top contacts horizontal bar chart."""
        if not top_contacts:
            return self._empty_chart("No data available")
            
        names = [c.name[:30] for c in top_contacts][::-1]  # Reverse for bottom-to-top
        totals = [c.total_messages for c in top_contacts][::-1]
        
        fig = go.Figure(data=[
            go.Bar(
                y=names,
                x=totals,
                orientation='h',
                marker_color='#ec4899',
                hovertemplate='%{y}<br>%{x} messages<extra></extra>'
            )
        ])
        
        fig.update_layout(
            title='Top 10 Contacts',
            xaxis_title='Total Messages',
            yaxis_title='Contact',
            template='plotly_white',
            height=400
        )
        
        return fig.to_html(include_plotlyjs='cdn', div_id='top_contacts', config={'displayModeBar': False})
        
    def _create_hourly_heatmap(self, heatmap_data: list) -> str:
        """Create hour x day heatmap."""
        if not heatmap_data:
            return self._empty_chart("No data available")
            
        # Prepare data matrix
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        hours = list(range(24))
        
        # Create matrix
        matrix = [[0 for _ in range(24)] for _ in range(7)]
        
        for item in heatmap_data:
            day_idx = item['day_num']
            hour = item['hour']
            count = item['count']
            matrix[day_idx][hour] = count
            
        fig = go.Figure(data=go.Heatmap(
            z=matrix,
            x=[f"{h:02d}:00" for h in hours],
            y=days,
            colorscale='Viridis',
            hovertemplate='%{y}<br>%{x}<br>%{z} messages<extra></extra>'
        ))
        
        fig.update_layout(
            title='Activity Heatmap (Day × Hour)',
            xaxis_title='Hour of Day',
            yaxis_title='Day of Week',
            template='plotly_white',
            height=400
        )
        
        return fig.to_html(include_plotlyjs='cdn', div_id='heatmap', config={'displayModeBar': False})
        
    def _create_sent_received_pie(self, sent: int, received: int) -> str:
        """Create sent vs received pie chart."""
        if sent == 0 and received == 0:
            return self._empty_chart("No data available")
            
        fig = go.Figure(data=[go.Pie(
            labels=['Sent', 'Received'],
            values=[sent, received],
            marker_colors=['#10b981', '#f59e0b'],
            hole=0.4,
            hovertemplate='%{label}<br>%{value} messages<br>%{percent}<extra></extra>'
        )])
        
        fig.update_layout(
            title='Sent vs Received',
            template='plotly_white',
            height=350
        )
        
        return fig.to_html(include_plotlyjs='cdn', div_id='sent_received', config={'displayModeBar': False})
        
    def _empty_chart(self, message: str) -> str:
        """Create an empty placeholder chart."""
        fig = go.Figure()
        fig.add_annotation(
            text=message,
            xref="paper",
            yref="paper",
            x=0.5,
            y=0.5,
            showarrow=False,
            font=dict(size=16, color='gray')
        )
        fig.update_layout(
            xaxis=dict(visible=False),
            yaxis=dict(visible=False),
            template='plotly_white',
            height=350
        )
        return fig.to_html(include_plotlyjs='cdn', config={'displayModeBar': False})

