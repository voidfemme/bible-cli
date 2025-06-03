#!/usr/bin/env python3
"""
Semantic search functionality for Bible CLI.
Uses sentence transformers to find verses with similar meanings.
"""

import json
import os
import pickle
import requests
import torch
import numpy as np
from typing import List, Dict, Tuple, Optional
from sentence_transformers import SentenceTransformer
from rich.console import Console
from rich.progress import Progress, TaskID

console = Console()

class BibleSemanticSearch:
    """Semantic search engine for Bible verses using sentence transformers."""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2", cache_dir: str = None):
        """
        Initialize the semantic search engine.
        
        Args:
            model_name: Name of the sentence transformer model to use
            cache_dir: Directory to cache embeddings and verse data
        """
        self.model_name = model_name
        self.cache_dir = cache_dir or os.path.expanduser("~/.cache/bible-cli")
        self.model = None
        self.verse_corpus = []
        self.verse_embeddings = None
        self.verse_metadata = []
        
        # Ensure cache directory exists
        os.makedirs(self.cache_dir, exist_ok=True)
        
        # File paths for cached data
        self.corpus_file = os.path.join(self.cache_dir, "verse_corpus.json")
        self.embeddings_file = os.path.join(self.cache_dir, f"embeddings_{model_name.replace('/', '_')}.pkl")
        self.metadata_file = os.path.join(self.cache_dir, "verse_metadata.json")
    
    def _load_model(self):
        """Load the sentence transformer model."""
        if self.model is None:
            console.print(f"[blue]Loading semantic search model: {self.model_name}[/blue]")
            self.model = SentenceTransformer(self.model_name)
    
    def _fetch_bible_corpus(self, books: List[str] = None, translation: str = "kjv") -> List[Dict]:
        """
        Fetch Bible verses to build the search corpus.
        
        Args:
            books: List of book names to include (None for all)
            translation: Bible translation to use
        
        Returns:
            List of verse dictionaries
        """
        # Popular books for initial corpus (to avoid huge downloads)
        if books is None:
            books = [
                "genesis", "exodus", "psalms", "proverbs", "ecclesiastes",
                "isaiah", "jeremiah", "matthew", "mark", "luke", "john", 
                "acts", "romans", "1corinthians", "2corinthians", "galatians",
                "ephesians", "philippians", "colossians", "1thessalonians",
                "2thessalonians", "1timothy", "2timothy", "titus", "hebrews",
                "james", "1peter", "2peter", "1john", "revelation"
            ]
        
        verses = []
        
        with Progress() as progress:
            task = progress.add_task("[green]Fetching Bible corpus...", total=len(books))
            
            for book in books:
                try:
                    # Fetch book data from getBible API
                    url = f"https://api.getbible.net/v2/{translation}/{book}"
                    response = requests.get(url, timeout=10)
                    
                    if response.status_code == 200:
                        book_data = response.json()
                        
                        if "chapters" in book_data:
                            for chapter_num, chapter_data in book_data["chapters"].items():
                                if "verses" in chapter_data:
                                    for verse_num, verse_data in chapter_data["verses"].items():
                                        verse_text = verse_data.get("text", "")
                                        if verse_text and len(verse_text.strip()) > 10:  # Filter very short verses
                                            verses.append({
                                                "text": verse_text.strip(),
                                                "reference": f"{book.title()} {chapter_num}:{verse_num}",
                                                "book": book,
                                                "chapter": int(chapter_num),
                                                "verse": int(verse_num),
                                                "translation": translation
                                            })
                    
                    progress.update(task, advance=1)
                    
                except Exception as e:
                    console.print(f"[yellow]Warning: Could not fetch {book}: {e}[/yellow]")
                    progress.update(task, advance=1)
        
        return verses
    
    def _build_corpus(self, force_rebuild: bool = False, translation: str = "kjv"):
        """Build or load the verse corpus."""
        if not force_rebuild and os.path.exists(self.corpus_file):
            console.print("[blue]Loading cached verse corpus...[/blue]")
            with open(self.corpus_file, 'r', encoding='utf-8') as f:
                corpus_data = json.load(f)
                self.verse_corpus = [verse["text"] for verse in corpus_data]
                self.verse_metadata = corpus_data
        else:
            console.print("[blue]Building verse corpus...[/blue]")
            verses = self._fetch_bible_corpus(translation=translation)
            self.verse_metadata = verses
            self.verse_corpus = [verse["text"] for verse in verses]
            
            # Cache the corpus
            with open(self.corpus_file, 'w', encoding='utf-8') as f:
                json.dump(verses, f, indent=2, ensure_ascii=False)
            
            with open(self.metadata_file, 'w', encoding='utf-8') as f:
                json.dump(verses, f, indent=2, ensure_ascii=False)
    
    def _build_embeddings(self, force_rebuild: bool = False):
        """Build or load verse embeddings."""
        if not force_rebuild and os.path.exists(self.embeddings_file):
            console.print("[blue]Loading cached embeddings...[/blue]")
            with open(self.embeddings_file, 'rb') as f:
                self.verse_embeddings = pickle.load(f)
        else:
            console.print("[blue]Computing verse embeddings...[/blue]")
            self._load_model()
            
            # Compute embeddings in batches for efficiency
            batch_size = 32
            embeddings = []
            
            with Progress() as progress:
                task = progress.add_task("[green]Computing embeddings...", total=len(self.verse_corpus))
                
                for i in range(0, len(self.verse_corpus), batch_size):
                    batch = self.verse_corpus[i:i + batch_size]
                    batch_embeddings = self.model.encode(batch, convert_to_tensor=True)
                    embeddings.append(batch_embeddings)
                    progress.update(task, advance=len(batch))
            
            # Concatenate all embeddings
            self.verse_embeddings = torch.cat(embeddings, dim=0)
            
            # Cache the embeddings
            with open(self.embeddings_file, 'wb') as f:
                pickle.dump(self.verse_embeddings, f)
    
    def initialize(self, force_rebuild: bool = False, translation: str = "kjv"):
        """Initialize the semantic search engine."""
        self._build_corpus(force_rebuild=force_rebuild, translation=translation)
        self._build_embeddings(force_rebuild=force_rebuild)
        console.print(f"[green]Semantic search initialized with {len(self.verse_corpus)} verses[/green]")
    
    def search(self, query: str, top_k: int = 10, min_score: float = 0.3) -> List[Dict]:
        """
        Perform semantic search for Bible verses.
        
        Args:
            query: Search query
            top_k: Number of top results to return
            min_score: Minimum similarity score threshold
        
        Returns:
            List of search results with metadata
        """
        if self.model is None:
            self._load_model()
        
        if self.verse_embeddings is None:
            raise ValueError("Search index not initialized. Call initialize() first.")
        
        # Encode the query
        query_embedding = self.model.encode([query], convert_to_tensor=True)
        
        # Compute similarity scores
        cos_scores = torch.cosine_similarity(query_embedding, self.verse_embeddings, dim=1)
        
        # Get top-k results
        top_results = torch.topk(cos_scores, k=min(top_k, len(cos_scores)))
        
        results = []
        for score, idx in zip(top_results.values, top_results.indices):
            score_float = score.item()
            if score_float >= min_score:
                verse_data = self.verse_metadata[idx.item()].copy()
                verse_data["similarity_score"] = score_float
                results.append(verse_data)
        
        return results
    
    def get_corpus_stats(self) -> Dict:
        """Get statistics about the corpus."""
        if not self.verse_metadata:
            return {}
        
        books = set(verse["book"] for verse in self.verse_metadata)
        total_verses = len(self.verse_metadata)
        
        return {
            "total_verses": total_verses,
            "total_books": len(books),
            "books": sorted(books),
            "translation": self.verse_metadata[0].get("translation", "unknown") if self.verse_metadata else "unknown"
        }


def format_search_results(results: List[Dict], format_type: str = "pretty") -> str:
    """Format semantic search results for output."""
    if not results:
        return "No results found."
    
    if format_type == "json":
        return json.dumps(results, indent=2, ensure_ascii=False)
    
    elif format_type == "csv":
        lines = ["reference,score,text"]
        for result in results:
            score = result.get("similarity_score", 0)
            ref = result.get("reference", "")
            text = result.get("text", "").replace('"', '""')
            lines.append(f'"{ref}",{score:.3f},"{text}"')
        return "\n".join(lines)
    
    elif format_type == "plain":
        return "\n".join(result.get("text", "") for result in results)
    
    else:  # pretty format
        output = []
        output.append(f"Found {len(results)} semantically similar verses:")
        output.append("=" * 50)
        
        for i, result in enumerate(results, 1):
            score = result.get("similarity_score", 0)
            ref = result.get("reference", "")
            text = result.get("text", "")
            
            output.append(f"\n{i}. {ref} (similarity: {score:.3f})")
            output.append(f"   {text}")
        
        return "\n".join(output)