#!/usr/bin/env python3
"""Tests for Bible CLI functionality."""

import unittest
from unittest.mock import patch, Mock
import json
import sys
import os

# Add src to path for importing
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from bible_cli import normalize_reference, fetch_passage, format_output


class TestBibleCLI(unittest.TestCase):
    
    def test_normalize_reference(self):
        """Test reference normalization."""
        test_cases = [
            ("John 3:16", "john 3:16"),
            ("jn 3:16", "john 3:16"),
            ("Gen 1:1", "genesis 1:1"),
            ("1Co 13", "1corinthians 13"),
            ("Ps 23", "psalms 23"),
            ("MATTHEW 5:3-12", "matthew 5:3-12"),
        ]
        
        for input_ref, expected in test_cases:
            with self.subTest(input_ref=input_ref):
                result = normalize_reference(input_ref)
                self.assertEqual(result, expected)
    
    @patch('bible_cli.requests.get')
    def test_fetch_passage_success(self, mock_get):
        """Test successful passage fetching."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "reference": "John 3:16",
            "verses": [
                {
                    "verse": 16,
                    "text": "For God so loved the world..."
                }
            ]
        }
        mock_get.return_value = mock_response
        
        result = fetch_passage("John 3:16", "kjv")
        self.assertIsNotNone(result)
        self.assertEqual(result["reference"], "John 3:16")
    
    @patch('bible_cli.requests.get')
    def test_fetch_passage_failure(self, mock_get):
        """Test passage fetching failure."""
        mock_response = Mock()
        mock_response.status_code = 404
        mock_get.return_value = mock_response
        
        result = fetch_passage("Invalid reference", "kjv")
        self.assertIsNone(result)
    
    def test_format_output_json(self):
        """Test JSON output formatting."""
        test_data = {
            "reference": "John 3:16",
            "verses": [
                {
                    "verse": 16,
                    "text": "For God so loved the world..."
                }
            ]
        }
        
        result = format_output(test_data, 'json', "John 3:16", "kjv")
        self.assertIn("John 3:16", result)
        self.assertIn("For God so loved", result)
        
        # Verify it's valid JSON
        parsed = json.loads(result)
        self.assertEqual(parsed["reference"], "John 3:16")
    
    def test_format_output_plain(self):
        """Test plain text output formatting."""
        test_data = {
            "verses": [
                {
                    "verse": 16,
                    "text": "For God so loved the world..."
                }
            ]
        }
        
        result = format_output(test_data, 'plain', "John 3:16", "kjv")
        self.assertEqual(result, "For God so loved the world...")
    
    def test_format_output_csv(self):
        """Test CSV output formatting."""
        test_data = {
            "verses": [
                {
                    "verse": 16,
                    "text": "For God so loved the world..."
                },
                {
                    "verse": 17,
                    "text": "For God didn't send his Son..."
                }
            ]
        }
        
        result = format_output(test_data, 'csv', "John 3:16-17", "kjv")
        lines = result.split('\n')
        self.assertEqual(lines[0], "verse,text")
        self.assertIn('16,"For God so loved', lines[1])
    
    def test_format_output_verse_per_line(self):
        """Test verse-per-line output formatting."""
        test_data = {
            "verses": [
                {
                    "verse": 16,
                    "text": "For God so loved the world..."
                },
                {
                    "verse": 17,
                    "text": "For God didn't send his Son..."
                }
            ]
        }
        
        result = format_output(test_data, 'verse-per-line', "John 3:16-17", "kjv")
        lines = result.split('\n')
        self.assertEqual(lines[0], "16: For God so loved the world...")
        self.assertEqual(lines[1], "17: For God didn't send his Son...")


if __name__ == '__main__':
    unittest.main()