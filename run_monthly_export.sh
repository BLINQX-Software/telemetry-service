#!/bin/bash
# Monthly telemetry export automation script
# This script can be scheduled via cron or CI/CD
#
# Usage:
#   ./run_monthly_export.sh                    - Use default/config month
#   ./run_monthly_export.sh --month=2025-11    - Override to November 2025
#   ./run_monthly_export.sh --month 2025-11    - Alternative syntax

set -e

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Load environment variables if .env exists
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
fi

# Parse command-line arguments
MONTH_ARG=""
while [[ $# -gt 0 ]]; do
    case $1 in
        --month=*)
            MONTH_ARG="${1#*=}"
            shift
            ;;
        --month)
            MONTH_ARG="$2"
            shift 2
            ;;
        *)
            echo "Unknown option: $1"
            echo "Usage: $0 [--month YYYY-MM]"
            exit 1
            ;;
    esac
done

# Build Python command with arguments
PYTHON_CMD="python3 export_telemetry.py"
if [ -n "$MONTH_ARG" ]; then
    PYTHON_CMD="$PYTHON_CMD --month $MONTH_ARG"
    echo "Using reporting month from command-line: $MONTH_ARG"
elif [ -n "$REPORTING_MONTH" ]; then
    echo "Using reporting month from environment: $REPORTING_MONTH"
else
    echo "Using reporting month from config.json"
fi

# Run export
echo "Starting telemetry export..."
$PYTHON_CMD

# Optional: Upload to cloud storage, send notifications, etc.
# ACTUAL_MONTH=$(echo "$PYTHON_CMD" | grep -oP '(?<=--month )\S+' || grep -oP 'reporting_month.*"\K[^"]+' config.json)
# aws s3 cp exports/ s3://your-bucket/telemetry/$ACTUAL_MONTH/ --recursive
# curl -X POST https://your-webhook-url -d "Telemetry export completed for $ACTUAL_MONTH"

echo "Export completed successfully!"

