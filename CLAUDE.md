# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a fully-featured Python-based Bible CLI application that allows users to retrieve Bible passages in multiple translations including Greek and Hebrew texts. The application is designed for Unix pipeline integration and provides flexible output formats.

Key features:
- Support for 20+ Bible translations (KJV, ESV, NIV, NASB, etc.)
- Original language support (Greek SBLGNT, Hebrew WLC)
- Multiple output formats (plain, JSON, CSV, TSV, verse-per-line)
- Pipeline-friendly design for bash integration
- Comprehensive reference parsing with abbreviation support

## Project Structure

- `src/bible_cli.py` - Main CLI application with Click framework
- `main.py` - Entry point for the application
- `tests/test_bible_cli.py` - Unit tests for core functionality
- `setup.py` - Package installation configuration
- `requirements.txt` - Python dependencies (requests, click, rich)

## Development Commands

```bash
# Set up virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt

# Install in development mode
pip install -e .

# Run the application
python main.py "John 3:16"
python main.py --help
python main.py --list-translations

# Run tests
python -m unittest tests.test_bible_cli -v

# Test CLI functionality
python main.py "John 3:16" -t esv --format json
python main.py "psalm 23" --format plain | wc -w
python main.py "genesis 1:1" --hebrew
```

## API Integration

The application uses multiple Bible APIs:
- **bible-api.com** - Primary API for common English translations
- **getBible API** - Fallback API with broader translation support
- Supports rate limiting and error handling

## Architecture Notes

- Uses Click framework for command-line interface
- Rich library for colored terminal output
- Requests library for HTTP API calls
- Modular design with separate functions for:
  - Reference normalization and parsing
  - API fetching with fallback support
  - Output formatting for different formats
  - Error handling and validation

## CLI Usage Examples

```bash
# Basic usage
bible "John 3:16"                    # KJV (default)
bible "John 3:16" -t esv             # English Standard Version
bible "jn 3:16" -t niv               # Abbreviations supported

# Original languages
bible "John 1:1" --greek             # Greek text
bible "Genesis 1:1" --hebrew         # Hebrew text

# Output formats
bible "John 3:16" --format json      # JSON output
bible "John 3:16" -q                 # Plain text (quiet)
bible "Matthew 5:3-12" --format csv  # CSV format

# Pipeline integration
bible "Psalm 23" -q | wc -w          # Count words
bible "John 3:16" --format json | jq '.verses[].text'
```

## Testing

The test suite covers:
- Reference normalization
- API fetching (with mocking)
- Output formatting for all formats
- Error handling scenarios

Run tests with: `python -m unittest tests.test_bible_cli -v`