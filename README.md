# Bible CLI

A powerful command-line tool for retrieving Bible passages in multiple translations, including Greek and Hebrew texts. Designed for seamless integration with Unix pipelines and other command-line utilities.

## Features

- **Multiple Translations**: Support for 20+ Bible translations including KJV, ESV, NIV, NASB, NLT, and more
- **Original Languages**: Access to Greek (SBLGNT, LXX) and Hebrew (WLC, BHS) texts
- **Flexible Output Formats**: Plain text, JSON, CSV, TSV, and formatted output
- **Pipeline Friendly**: Designed to work seamlessly with other bash utilities
- **Reference Parsing**: Smart parsing of various reference formats
- **Unicode Support**: Full support for Greek and Hebrew characters
- **Semantic Search**: AI-powered search to find verses by meaning, not just keywords

## Installation

### Quick Install (Recommended)

```bash
# Clone the repository
git clone https://github.com/voidfemme/bible-cli.git
cd bible-cli

# Run the installation script
./install.sh
```

This will install the `bible` command globally, making it available from anywhere in your terminal.

### Alternative Installation Methods

#### Using Make
```bash
make install          # Install globally
make dev              # Development setup
make help             # See all options
```

#### Using pip (Development)
```bash
pip install -e .      # Install in development mode
```

#### Manual Setup
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
python main.py "John 3:16"  # Run directly
```

### Uninstallation

```bash
./uninstall.sh        # Remove global installation
# OR
make uninstall
```

## Usage

### Basic Usage

```bash
# Get a verse in King James Version (default)
bible "John 3:16"

# Specify a translation
bible "John 3:16" -t esv

# Get a range of verses
bible "Genesis 1:1-10" -t niv

# Use abbreviations
bible "jn 3:16" -t nasb
bible "ps 23" -t nlt
```

### Original Languages

```bash
# Get Greek text
bible "John 1:1" --greek
bible "Matthew 5:3-12" --greek

# Get Hebrew text  
bible "Genesis 1:1" --hebrew
bible "Psalm 23" --hebrew
```

### Output Formats

```bash
# Plain text (great for piping)
bible "John 3:16" --format plain

# JSON output
bible "John 3:16" --format json

# One verse per line
bible "Matthew 5:3-10" --format verse-per-line

# CSV format
bible "Psalm 23" --format csv

# Quiet mode (same as --format plain)
bible "John 3:16" -q
```

### Semantic Search (AI-Powered)

First, initialize the search corpus (one-time setup):
```bash
# Initialize semantic search (downloads ~30MB of verses and AI model)
bible --init-search
```

Then search by meaning instead of exact words:
```bash
# Find verses about loving enemies
bible "love your enemies" --search

# Find verses about faith and works
bible "faith without works" --search --search-limit 5

# Find comfort verses
bible "comfort in times of trouble" --search

# Search with custom similarity threshold
bible "forgiveness" --search --min-score 0.4

# Get search results as JSON
bible "hope in difficult times" --search --format json
```

### Pipeline Integration

```bash
# Count words in a passage
bible "Psalm 23" -q | wc -w

# Search for specific words
bible "1 Corinthians 13" -q | grep -i love

# Process with jq
bible "John 3:16" --format json | jq '.verses[].text'

# Semantic search with jq processing
bible "peace" --search --format json | jq -r '.[] | "\(.reference): \(.text)"'

# Get multiple passages
echo -e "John 3:16\nPsalm 23:1\nGenesis 1:1" | while read ref; do bible "$ref" -q; done

# Extract just verse numbers and text
bible "Matthew 5:3-12" --format json | jq -r '.verses[] | "\(.verse): \(.text)"'
```

## Available Translations

Use `bible --list-translations` to see all available translations:

### English Translations
- **kjv** - King James Version
- **esv** - English Standard Version  
- **niv** - New International Version
- **nasb** - New American Standard Bible
- **nlt** - New Living Translation
- **nrsv** - New Revised Standard Version
- **amp** - Amplified Bible
- **msg** - The Message
- **net** - New English Translation

### Original Languages
- **sblgnt** - SBL Greek New Testament
- **lxx** - Septuagint (Greek Old Testament)
- **wlc** - Westminster Leningrad Codex (Hebrew)
- **bhshe** - Biblia Hebraica Stuttgartensia

### Other Languages
- **vulgate** - Latin Vulgate
- **rv1960** - Reina-Valera 1960 (Spanish)
- **seg** - Louis Segond (French)
- **elb** - Elberfelder Bibel (German)

## Reference Formats

The CLI supports various reference formats:

```bash
bible "John 3:16"          # Full book name
bible "jn 3:16"            # Common abbreviation
bible "john 3:16"          # Case insensitive
bible "Genesis 1:1-10"     # Verse ranges
bible "psalm 23"           # Entire chapter
bible "1 corinthians 13"   # Books with numbers
bible "1co 13"             # Abbreviated numbered books
```

## Command Line Options

```
Usage: bible [OPTIONS] REFERENCE

  Bible CLI - Retrieve Bible passages in multiple translations.

Options:
  -t, --translation TEXT     Bible translation (kjv, esv, niv, nasb, etc.)
  -f, --format [pretty|plain|json|csv|tsv|verse-per-line]
                             Output format
  --list-translations        List available translations
  -q, --quiet                Suppress headers and formatting (same as --format=plain)
  --greek                    Use Greek text (SBLGNT)
  --hebrew                   Use Hebrew text (WLC)
  --no-color                 Disable colored output
  --search                   Perform semantic search instead of reference lookup
  --init-search              Initialize semantic search corpus (required for first use)
  --search-limit INTEGER     Number of search results to return (default: 10)
  --min-score FLOAT          Minimum similarity score for search results (default: 0.3)
  --help                     Show this message and exit.
```

## Examples

### Daily Reading Script
```bash
#!/bin/bash
# daily-reading.sh
echo "Today's Reading:"
bible "Psalm $(date +%d)" -t esv
echo ""
bible "Proverbs $(date +%d)" -t esv
```

### Word Study
```bash
# Find all occurrences of "love" in 1 Corinthians 13
bible "1 Corinthians 13" -q | grep -o -i love | wc -l

# Compare translations
echo "=== KJV ===" && bible "John 3:16" -t kjv -q
echo "=== ESV ===" && bible "John 3:16" -t esv -q  
echo "=== Greek ===" && bible "John 3:16" --greek -q
```

### Batch Processing
```bash
# Process multiple references
cat references.txt | while read ref; do
  echo "Reference: $ref"
  bible "$ref" -t esv -q
  echo "---"
done
```

## License

MIT License - see LICENSE file for details.

## Contributing

Contributions welcome! Please feel free to submit a Pull Request.