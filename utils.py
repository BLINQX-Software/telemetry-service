"""Utility functions for telemetry export tool."""

import json
import csv
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any


def get_month_range(month_str: str) -> tuple:
    """
    Convert YYYY-MM string to ISO 8601 start and end timestamps.
    
    Args:
        month_str: Month in YYYY-MM format
        
    Returns:
        Tuple of (start_iso, end_iso) timestamps
    """
    year, month = map(int, month_str.split("-"))
    
    # Start of month
    start = datetime(year, month, 1)
    
    # End of month (start of next month)
    if month == 12:
        end = datetime(year + 1, 1, 1)
    else:
        end = datetime(year, month + 1, 1)
    
    return start.isoformat() + "Z", end.isoformat() + "Z"


def export_data(data: List[Dict[str, Any]], filename: str, format: str, output_dir: str):
    """
    Export data to JSON or CSV format.
    
    Args:
        data: List of dictionaries to export
        filename: Base filename (without extension)
        format: Export format ('json' or 'csv')
        output_dir: Output directory path
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    if format.lower() == "json":
        filepath = output_path / f"{filename}.json"
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"✓ Exported {len(data)} records to {filepath}")
        
    elif format.lower() == "csv":
        if not data:
            print(f"⚠ No data to export for {filename}")
            return
            
        filepath = output_path / f"{filename}.csv"
        
        # Get all unique keys from all records
        fieldnames = set()
        for record in data:
            fieldnames.update(record.keys())
        fieldnames = sorted(fieldnames)
        
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(data)
        print(f"✓ Exported {len(data)} records to {filepath}")
    else:
        raise ValueError(f"Unsupported format: {format}")


def load_config(config_path: str = "config.json") -> Dict[str, Any]:
    """
    Load configuration from JSON file.
    
    Args:
        config_path: Path to config file
        
    Returns:
        Configuration dictionary
    """
    with open(config_path, "r") as f:
        return json.load(f)


def log_info(message: str):
    """Log informational message."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] INFO: {message}")


def log_error(message: str):
    """Log error message."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] ERROR: {message}")


def log_warning(message: str):
    """Log warning message."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] WARNING: {message}")

