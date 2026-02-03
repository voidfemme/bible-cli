#!/usr/bin/env python3
"""
Bible CLI - A command line tool for retrieving Bible passages in multiple translations.
Supports English, Greek, Hebrew and many other languages.
Designed for Unix pipeline integration.
"""

import click
import requests
import json
import sys
import re
from typing import Optional, Dict, List, Union
from rich.console import Console
from rich.text import Text

# Import semantic search (optional dependency)
try:
    from .semantic_search import BibleSemanticSearch, format_search_results
    SEMANTIC_SEARCH_AVAILABLE = True
except ImportError:
    SEMANTIC_SEARCH_AVAILABLE = False

console = Console(file=sys.stderr)

AVAILABLE_TRANSLATIONS = {
    # English translations
    'kjv': 'King James Version',
    'esv': 'English Standard Version', 
    'niv': 'New International Version',
    'nasb': 'New American Standard Bible',
    'nlt': 'New Living Translation',
    'nrsv': 'New Revised Standard Version',
    'rsv': 'Revised Standard Version',
    'amp': 'Amplified Bible',
    'msg': 'The Message',
    'nkjv': 'New King James Version',
    'csb': 'Christian Standard Bible',
    'net': 'New English Translation',
    
    # Greek/Hebrew original texts
    'lxx': 'Septuagint (Greek Old Testament)',
    'sblgnt': 'SBL Greek New Testament',
    'na28': 'Nestle-Aland 28th Edition',
    'wlc': 'Westminster Leningrad Codex (Hebrew)',
    'bhshe': 'Biblia Hebraica Stuttgartensia',
    'codex': 'Codex Sinaiticus',
    
    # Other languages
    'vulgate': 'Latin Vulgate',
    'rv1960': 'Reina-Valera 1960 (Spanish)',
    'elb': 'Elberfelder Bibel (German)',
    'seg': 'Louis Segond (French)',
    'rso': 'Russian Synodal',
    'chs': 'Chinese Union Version Simplified',
    'cht': 'Chinese Union Version Traditional',
}

def normalize_reference(reference: str) -> str:
    """Normalize Bible reference to standard format."""
    # Handle common abbreviations and formats
    reference = reference.strip()
    
    # Book name mappings for common abbreviations
    book_mappings = {
        'gen': 'genesis', 'ge': 'genesis',
        'exo': 'exodus', 'ex': 'exodus',
        'lev': 'leviticus', 'le': 'leviticus',
        'num': 'numbers', 'nu': 'numbers',
        'deu': 'deuteronomy', 'dt': 'deuteronomy',
        'jos': 'joshua', 'jsh': 'joshua',
        'jdg': 'judges', 'jg': 'judges',
        'rut': 'ruth', 'ru': 'ruth',
        '1sa': '1samuel', '2sa': '2samuel',
        '1ki': '1kings', '2ki': '2kings',
        '1ch': '1chronicles', '2ch': '2chronicles',
        'ezr': 'ezra', 'neh': 'nehemiah',
        'est': 'esther', 'job': 'job',
        'psa': 'psalms', 'ps': 'psalms',
        'pro': 'proverbs', 'pr': 'proverbs',
        'ecc': 'ecclesiastes', 'ec': 'ecclesiastes',
        'son': 'song', 'ss': 'song',
        'isa': 'isaiah', 'is': 'isaiah',
        'jer': 'jeremiah', 'je': 'jeremiah',
        'lam': 'lamentations', 'la': 'lamentations',
        'eze': 'ezekiel', 'ez': 'ezekiel',
        'dan': 'daniel', 'da': 'daniel',
        'hos': 'hosea', 'ho': 'hosea',
        'joe': 'joel', 'jl': 'joel',
        'amo': 'amos', 'am': 'amos',
        'oba': 'obadiah', 'ob': 'obadiah',
        'jon': 'jonah', 'jnh': 'jonah',
        'mic': 'micah', 'mi': 'micah',
        'nah': 'nahum', 'na': 'nahum',
        'hab': 'habakkuk', 'hb': 'habakkuk',
        'zep': 'zephaniah', 'zp': 'zephaniah',
        'hag': 'haggai', 'hg': 'haggai',
        'zec': 'zechariah', 'zc': 'zechariah',
        'mal': 'malachi', 'ml': 'malachi',
        'mat': 'matthew', 'mt': 'matthew',
        'mar': 'mark', 'mk': 'mark',
        'luk': 'luke', 'lk': 'luke',
        'joh': 'john', 'jn': 'john',
        'act': 'acts', 'ac': 'acts',
        'rom': 'romans', 'ro': 'romans',
        '1co': '1corinthians', '2co': '2corinthians',
        'gal': 'galatians', 'ga': 'galatians',
        'eph': 'ephesians', 'ep': 'ephesians',
        'phi': 'philippians', 'ph': 'philippians',
        'col': 'colossians', 'cl': 'colossians',
        '1th': '1thessalonians', '2th': '2thessalonians',
        '1ti': '1timothy', '2ti': '2timothy',
        'tit': 'titus', 'ti': 'titus',
        'phm': 'philemon', 'pm': 'philemon',
        'heb': 'hebrews', 'he': 'hebrews',
        'jas': 'james', 'jm': 'james',
        '1pe': '1peter', '2pe': '2peter',
        '1jo': '1john', '2jo': '2john', '3jo': '3john',
        'jud': 'jude', 'jde': 'jude',
        'rev': 'revelation', 're': 'revelation',
    }
    
    # Split reference into components
    parts = reference.lower().split()
    if len(parts) >= 2:
        book_part = parts[0]
        chapter_verse = ' '.join(parts[1:])
        
        # Map abbreviation if found
        if book_part in book_mappings:
            return f"{book_mappings[book_part]} {chapter_verse}"
    
    return reference.lower()

def fetch_passage(reference: str, translation: str = 'kjv') -> Optional[Dict]:
    """Fetch Bible passage from API."""
    try:
        # Verify translation support
        if translation not in AVAILABLE_TRANSLATIONS:
            console.print("[red]Translation not recognized.[/red]")
            console.print("Try 'bible --list-translations' for a list of supported translations.")
            sys.exit(1)

        # Try bible-api.com first (supports many translations)
        if translation.lower() in ['kjv', 'bbe', 'asv', 'basicenglish', 'darby', 'douayrheims', 'webster', 'weymouth', 'ylt']:
            url = f"https://bible-api.com/{reference}"
            if translation.lower() != 'kjv':
                url += f"?translation={translation}"
            
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                return response.json()
        
        # Fallback to getBible API
        normalized_ref = normalize_reference(reference)
        # Parse reference for getBible API format
        parts = normalized_ref.split()
        if len(parts) >= 2:
            book = parts[0]
            chapter_verse = ' '.join(parts[1:])
            
            # Try to extract chapter and verse
            cv_match = re.match(r'(\d+):?(\d+)?(?:-(\d+))?', chapter_verse)
            if cv_match:
                chapter = cv_match.group(1)
                verse_start = cv_match.group(2)
                verse_end = cv_match.group(3)
                
                url = f"https://api.getbible.net/v2/{translation}/{book}/{chapter}"
                if verse_start:
                    url += f"/{verse_start}"
                    if verse_end:
                        url += f"-{verse_end}"
                
                response = requests.get(url, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    return data
        
        return None
        
    except requests.RequestException as e:
        console.print(f"[red]Error fetching passage: {e}[/red]")
        return None

def format_output(data: Dict, format_type: str, reference: str, translation: str) -> str:
    """Format the Bible passage output."""
    if not data:
        return ""
    
    if format_type == 'json':
        return json.dumps(data, indent=2, ensure_ascii=False)
    
    elif format_type == 'csv':
        # Extract verses for CSV format
        verses = []
        if 'verses' in data:
            for verse in data['verses']:
                verses.append(f'"{verse.get("verse", "")},"{verse.get("text", "").replace('"', '""')}"')
        return "verse,text\n" + "\n".join(verses)
    
    elif format_type == 'tsv':
        # Extract verses for TSV format
        verses = []
        if 'verses' in data:
            for verse in data['verses']:
                verses.append(f"{verse.get('verse', '')}\t{verse.get('text', '')}")
        return "verse\ttext\n" + "\n".join(verses)
    
    elif format_type == 'plain':
        # Plain text format for piping
        text_parts = []
        if 'verses' in data:
            for verse in data['verses']:
                text_parts.append(verse.get('text', ''))
        elif 'text' in data:
            text_parts.append(data['text'])
        return ' '.join(text_parts)
    
    elif format_type == 'verse-per-line':
        # One verse per line
        lines = []
        if 'verses' in data:
            for verse in data['verses']:
                lines.append(f"{verse.get('verse', '')}: {verse.get('text', '')}")
        return '\n'.join(lines)
    
    else:  # default/pretty format
        output = []
        
        # Add header
        ref_display = data.get('reference', reference)
        trans_display = AVAILABLE_TRANSLATIONS.get(translation.lower(), translation.upper())
        output.append(f"{ref_display} ({trans_display})")
        output.append("=" * len(output[0]))
        output.append("")
        
        # Add verses
        if 'verses' in data:
            for verse in data['verses']:
                verse_num = verse.get('verse', '')
                verse_text = verse.get('text', '')
                output.append(f"{verse_num:>3}. {verse_text}")
        elif 'text' in data:
            output.append(data['text'])
        
        return '\n'.join(output)

@click.command()
@click.argument('reference', required=False)
@click.option('-t', '--translation', default='kjv', 
              help='Bible translation (kjv, esv, niv, nasb, etc.)')
@click.option('-f', '--format', 'output_format', 
              type=click.Choice(['pretty', 'plain', 'json', 'csv', 'tsv', 'verse-per-line']),
              default='pretty', help='Output format')
@click.option('--list-translations', is_flag=True, 
              help='List available translations')
@click.option('-q', '--quiet', is_flag=True, 
              help='Suppress headers and formatting (same as --format=plain)')
@click.option('--greek', is_flag=True, 
              help='Use Greek text (SBLGNT)')
@click.option('--hebrew', is_flag=True, 
              help='Use Hebrew text (WLC)')
@click.option('--no-color', is_flag=True, 
              help='Disable colored output')
@click.option('--search', 'semantic_search', is_flag=True,
              help='Perform semantic search instead of reference lookup')
@click.option('--init-search', is_flag=True,
              help='Initialize semantic search corpus (required for first use)')
@click.option('--search-limit', default=10, type=int,
              help='Number of search results to return (default: 10)')
@click.option('--min-score', default=0.3, type=float,
              help='Minimum similarity score for search results (default: 0.3)')
def main(reference, translation, output_format, list_translations, quiet, greek, hebrew, no_color, 
         semantic_search, init_search, search_limit, min_score):
    """
    Bible CLI - Retrieve Bible passages in multiple translations.
    
    REFERENCE can be in various formats:
    - "John 3:16"
    - "jn 3:16"
    - "Genesis 1:1-10"
    - "psalm 23"
    - "1co 13"
    
    Examples:
    bible "John 3:16" -t esv
    bible "psalm 23" --format json | jq '.verses[].text'
    bible "gen 1:1" --hebrew
    bible "mat 5:3-12" --format plain | wc -w
    
    Semantic Search Examples:
    bible --init-search  # Initialize search corpus (first time only)
    bible "love your enemies" --search
    bible "faith without works" --search --search-limit 5
    bible "comfort in times of trouble" --search --format json
    """
    
    # Initialize console first
    if no_color:
        console = Console(color_system=None)
    else:
        console = Console()
    
    if list_translations:
        console.print("\n[bold]Available Translations:[/bold]")
        for code, name in AVAILABLE_TRANSLATIONS.items():
            console.print(f"  [cyan]{code:10}[/cyan] {name}")
        return
    
    # Handle semantic search initialization
    if init_search:
        if not SEMANTIC_SEARCH_AVAILABLE:
            console.print("[red]Semantic search not available. Install with: pip install sentence-transformers torch[/red]")
            sys.exit(1)
        
        search_engine = BibleSemanticSearch()
        search_engine.initialize(force_rebuild=True, translation=translation)
        console.print("[green]✅ Semantic search corpus initialized![/green]")
        return
    
    # Handle semantic search
    if semantic_search:
        if not SEMANTIC_SEARCH_AVAILABLE:
            console.print("[red]Semantic search not available. Install with: pip install sentence-transformers torch[/red]")
            sys.exit(1)
        
        if not reference:
            console.print("[red]Error: Search query required for semantic search.[/red]")
            console.print("Try 'bible \"love your enemies\" --search'")
            sys.exit(1)
        
        search_engine = BibleSemanticSearch()
        try:
            search_engine.initialize(translation=translation)
        except FileNotFoundError:
            console.print("[red]Semantic search corpus not found. Run 'bible --init-search' first.[/red]")
            sys.exit(1)
        
        results = search_engine.search(reference, top_k=search_limit, min_score=min_score)
        
        if not results:
            console.print(f"[yellow]No verses found for query: '{reference}'[/yellow]")
            console.print("Try lowering --min-score or using different search terms.")
            sys.exit(1)
        
        output = format_search_results(results, output_format)
        
        if output_format == 'pretty' and not no_color:
            console.print(output)
        else:
            print(output)
        return
    
    if not reference:
        console.print("[red]Error: Missing argument 'REFERENCE'.[/red]")
        console.print("Try 'bible --help' for help.")
        sys.exit(1)
    
    # Handle special translation flags
    if greek:
        translation = 'sblgnt'
    elif hebrew:
        translation = 'wlc'
    
    # Handle quiet flag
    if quiet:
        output_format = 'plain'
    
    # Fetch the passage
    data = fetch_passage(reference, translation)
    
    if not data:
        console.print(f"[red]Could not retrieve passage: {reference} in {AVAILABLE_TRANSLATIONS[translation]} [/red]")
        sys.exit(1)
    
    # Format and output
    output = format_output(data, output_format, reference, translation)
    
    if output_format == 'pretty' and not no_color:
        # Use rich formatting for pretty output
        console.print(output)
    else:
        # Plain output for piping
        print(output)

if __name__ == '__main__':
    main()