"""AI tool usage exporter for GitHub Copilot, Cursor, and other AI tools."""

import csv
from typing import List, Dict, Any
from pathlib import Path
from utils import log_info, log_error, log_warning


class CopilotUsageExporter:
    """Export GitHub Copilot usage from admin activity report."""
    
    def export_usage(self, report_path: str) -> List[Dict[str, Any]]:
        """
        Export Copilot usage from CSV report.
        
        Args:
            report_path: Path to Copilot activity report CSV
            
        Returns:
            List of usage records
        """
        usage_data = []
        
        if not report_path or not Path(report_path).exists():
            log_warning(f"Copilot report not found at {report_path}")
            return usage_data
        
        try:
            log_info(f"Reading Copilot usage from {report_path}")
            
            with open(report_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                
                for row in reader:
                    usage_record = {
                        "platform": "github_copilot",
                        "user": row.get('User', row.get('user', 'Unknown')),
                        "date": row.get('Date', row.get('date', '')),
                        "active": row.get('Active', row.get('active', 'false')),
                        # Include all other fields from the report
                        **{k: v for k, v in row.items() if k not in ['User', 'user', 'Date', 'date', 'Active', 'active']}
                    }
                    usage_data.append(usage_record)
            
            log_info(f"Retrieved {len(usage_data)} Copilot usage records")
            
        except Exception as e:
            log_error(f"Error reading Copilot report: {str(e)}")
        
        return usage_data


class CursorUsageExporter:
    """Export Cursor usage from admin export or API."""
    
    def export_usage(self, report_path: str = None, api_key: str = None, team_id: str = None) -> List[Dict[str, Any]]:
        """
        Export Cursor usage from CSV export or API.
        
        Args:
            report_path: Path to Cursor usage export CSV
            api_key: Cursor API key (if using API)
            team_id: Cursor team ID (if using API)
            
        Returns:
            List of usage records
        """
        usage_data = []
        
        # Try CSV export first
        if report_path and Path(report_path).exists():
            try:
                log_info(f"Reading Cursor usage from {report_path}")
                
                with open(report_path, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    
                    for row in reader:
                        usage_record = {
                            "platform": "cursor",
                            "user": row.get('User', row.get('user', 'Unknown')),
                            "date": row.get('Date', row.get('date', '')),
                            "active": row.get('Active', row.get('active', 'false')),
                            # Include all other fields from the report
                            **{k: v for k, v in row.items() if k not in ['User', 'user', 'Date', 'date', 'Active', 'active']}
                        }
                        usage_data.append(usage_record)
                
                log_info(f"Retrieved {len(usage_data)} Cursor usage records from CSV")
                
            except Exception as e:
                log_error(f"Error reading Cursor report: {str(e)}")
        
        # TODO: Add API integration when Cursor provides official API
        elif api_key and team_id:
            log_warning("Cursor API integration not yet implemented. Please use CSV export.")
        
        else:
            log_warning("No Cursor usage data source configured")
        
        return usage_data


class GenericAIToolExporter:
    """Export usage from other AI tools via CSV export."""
    
    def export_usage(self, tool_name: str, report_path: str) -> List[Dict[str, Any]]:
        """
        Export AI tool usage from CSV export.
        
        Args:
            tool_name: Name of the AI tool
            report_path: Path to usage export CSV
            
        Returns:
            List of usage records
        """
        usage_data = []
        
        if not report_path or not Path(report_path).exists():
            log_warning(f"{tool_name} report not found at {report_path}")
            return usage_data
        
        try:
            log_info(f"Reading {tool_name} usage from {report_path}")
            
            with open(report_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                
                for row in reader:
                    usage_record = {
                        "platform": tool_name.lower().replace(' ', '_'),
                        **row
                    }
                    usage_data.append(usage_record)
            
            log_info(f"Retrieved {len(usage_data)} {tool_name} usage records")
            
        except Exception as e:
            log_error(f"Error reading {tool_name} report: {str(e)}")
        
        return usage_data

