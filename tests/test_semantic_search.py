#!/usr/bin/env python3
"""Tests for semantic search functionality."""

import unittest
import sys
import os
import tempfile
import shutil
from unittest.mock import patch, Mock

# Add src to path for importing
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

try:
    from semantic_search import BibleSemanticSearch, format_search_results
    SEMANTIC_SEARCH_AVAILABLE = True
except ImportError:
    SEMANTIC_SEARCH_AVAILABLE = False


@unittest.skipIf(not SEMANTIC_SEARCH_AVAILABLE, "Semantic search dependencies not available")
class TestBibleSemanticSearch(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.search_engine = BibleSemanticSearch(cache_dir=self.temp_dir)
        
        # Mock verse data for testing
        self.mock_verses = [
            {
                "text": "For God so loved the world that he gave his one and only Son",
                "reference": "John 3:16",
                "book": "john",
                "chapter": 3,
                "verse": 16,
                "translation": "kjv"
            },
            {
                "text": "Love your enemies and pray for those who persecute you",
                "reference": "Matthew 5:44",
                "book": "matthew", 
                "chapter": 5,
                "verse": 44,
                "translation": "kjv"
            },
            {
                "text": "Faith without works is dead",
                "reference": "James 2:26",
                "book": "james",
                "chapter": 2,
                "verse": 26,
                "translation": "kjv"
            }
        ]
    
    def tearDown(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    @patch('semantic_search.requests.get')
    def test_fetch_bible_corpus(self, mock_get):
        """Test fetching Bible corpus."""
        # Mock API response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "chapters": {
                "3": {
                    "verses": {
                        "16": {"text": "For God so loved the world that he gave his one and only Son"}
                    }
                }
            }
        }
        mock_get.return_value = mock_response
        
        verses = self.search_engine._fetch_bible_corpus(books=["john"])
        self.assertGreater(len(verses), 0)
        self.assertIn("text", verses[0])
        self.assertIn("reference", verses[0])
    
    def test_get_corpus_stats(self):
        """Test corpus statistics."""
        self.search_engine.verse_metadata = self.mock_verses
        stats = self.search_engine.get_corpus_stats()
        
        self.assertEqual(stats["total_verses"], 3)
        self.assertEqual(stats["translation"], "kjv")
        self.assertIn("john", stats["books"])
    
    def test_format_search_results_json(self):
        """Test JSON format for search results."""
        results = self.mock_verses[:2]
        output = format_search_results(results, "json")
        
        self.assertIn("John 3:16", output)
        self.assertIn("Matthew 5:44", output)
        
        # Verify it's valid JSON
        import json
        parsed = json.loads(output)
        self.assertEqual(len(parsed), 2)
    
    def test_format_search_results_csv(self):
        """Test CSV format for search results."""
        results = [
            {
                "reference": "John 3:16",
                "text": "For God so loved the world",
                "similarity_score": 0.95
            }
        ]
        
        output = format_search_results(results, "csv")
        lines = output.split('\n')
        
        self.assertEqual(lines[0], "reference,score,text")
        self.assertIn("John 3:16", lines[1])
        self.assertIn("0.950", lines[1])
    
    def test_format_search_results_plain(self):
        """Test plain text format for search results."""
        results = [
            {"text": "For God so loved the world"},
            {"text": "Love your enemies"}
        ]
        
        output = format_search_results(results, "plain")
        self.assertIn("For God so loved", output)
        self.assertIn("Love your enemies", output)
    
    def test_format_search_results_pretty(self):
        """Test pretty format for search results."""
        results = [
            {
                "reference": "John 3:16",
                "text": "For God so loved the world",
                "similarity_score": 0.95
            }
        ]
        
        output = format_search_results(results, "pretty")
        self.assertIn("Found 1 semantically similar verses", output)
        self.assertIn("John 3:16", output)
        self.assertIn("similarity: 0.950", output)
    
    def test_format_search_results_empty(self):
        """Test formatting with no results."""
        output = format_search_results([], "pretty")
        self.assertEqual(output, "No results found.")


if __name__ == '__main__':
    unittest.main()