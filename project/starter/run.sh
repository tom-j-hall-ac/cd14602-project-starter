#!/bin/bash

# Flashcard Quizzer CLI Runner
# Usage: ./run.sh [--data-dir DIR] [--mask PATTERN] [--mode MODE]

set -e

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Change to the script directory
cd "$SCRIPT_DIR"

# Set Python path to include current directory
export PYTHONPATH="${SCRIPT_DIR}:${PYTHONPATH}"

# Default values
# DATA_DIR="${FLASHCARD_DATA_DIR:-./decks}"
DATA_DIR="${FLASHCARD_DATA_DIR:-./data}"
FILE_MASK="${FLASHCARD_FILE_MASK:-*.json}"
MODE="${FLASHCARD_MODE:-acronym}"

# Parse command-line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --data-dir)
            DATA_DIR="$2"
            shift 2
            ;;
        --mask)
            FILE_MASK="$2"
            shift 2
            ;;
        --mode)
            MODE="$2"
            shift 2
            ;;
        --help)
            echo "Flashcard Quizzer"
            echo "Usage: $0 [OPTIONS]"
            echo ""
            echo "Options:"
            echo "  --data-dir DIR      Directory containing flashcard JSON files (default: ./decks)"
            echo "  --mask PATTERN      Glob pattern for flashcard files (default: *.json)"
            echo "  --mode MODE         Quiz mode: acronym, definition, or random (default: acronym)"
            echo "  --help              Show this help message"
            echo ""
            echo "Examples:"
            echo "  $0"
            echo "  $0 --mode random"
            echo "  $0 --data-dir ./custom_decks --mode definition"
            echo ""
            echo "Environment variables:"
            echo "  FLASHCARD_DATA_DIR  Override --data-dir"
            echo "  FLASHCARD_FILE_MASK Override --mask"
            echo "  FLASHCARD_MODE      Override --mode"
            exit 0
            ;;
        *)
            echo "Unknown option: $1"
            echo "Use --help for usage information"
            exit 1
            ;;
    esac
done

# Verify Python is available
if ! command -v python &> /dev/null; then
    echo "Error: Python is not installed or not in PATH"
    exit 1
fi

# Verify main.py exists
if [ ! -f "main.py" ]; then
    echo "Error: main.py not found in $SCRIPT_DIR"
    exit 1
fi

# Verify data directory exists
if [ ! -d "$DATA_DIR" ]; then
    echo "Error: Data directory not found: $DATA_DIR"
    exit 1
fi

# Run the application
echo "Flashcard Quizzer"
echo "================="
echo "Data directory: $DATA_DIR"
echo "File pattern: $FILE_MASK"
echo "Quiz mode: $MODE"
echo ""

python main.py --data-dir "$DATA_DIR" --mask "$FILE_MASK" --mode "$MODE"
