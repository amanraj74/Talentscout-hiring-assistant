"""
Data handling utilities for storing and retrieving candidate information
Implements secure JSON-based storage with privacy compliance
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional
from config.settings import settings


class DataHandler:
    """Handles secure storage and retrieval of candidate data"""
    
    def __init__(self):
        """Initialize data handler and ensure data directory exists"""
        os.makedirs(settings.DATA_DIR, exist_ok=True)
        self._ensure_data_file()
    
    def _ensure_data_file(self):
        """Create candidates file if it doesn't exist"""
        if not os.path.exists(settings.CANDIDATES_FILE):
            with open(settings.CANDIDATES_FILE, 'w') as f:
                json.dump({"candidates": []}, f, indent=2)
    
    def save_candidate(self, candidate_data: Dict) -> bool:
        """
        Save candidate information to storage
        
        Args:
            candidate_data: Dictionary containing candidate information
            
        Returns:
            Boolean indicating success
        """
        try:
            # Add timestamp
            candidate_data['timestamp'] = datetime.now().isoformat()
            candidate_data['id'] = self._generate_candidate_id()
            
            # Read existing data
            with open(settings.CANDIDATES_FILE, 'r') as f:
                data = json.load(f)
            
            # Append new candidate
            data['candidates'].append(candidate_data)
            
            # Write back
            with open(settings.CANDIDATES_FILE, 'w') as f:
                json.dump(data, f, indent=2)
            
            return True
        except Exception as e:
            print(f"Error saving candidate: {e}")
            return False
    
    def _generate_candidate_id(self) -> str:
        """Generate unique candidate ID"""
        with open(settings.CANDIDATES_FILE, 'r') as f:
            data = json.load(f)
        count = len(data['candidates']) + 1
        return f"CAND{count:05d}"
    
    def get_all_candidates(self) -> List[Dict]:
        """Retrieve all candidate records"""
        try:
            with open(settings.CANDIDATES_FILE, 'r') as f:
                data = json.load(f)
            return data.get('candidates', [])
        except Exception:
            return []
    
    def export_candidate_summary(self, candidate_data: Dict) -> str:
        """
        Generate a formatted summary of candidate information
        
        Args:
            candidate_data: Candidate information dictionary
            
        Returns:
            Formatted string summary
        """
        summary = f"""
╔══════════════════════════════════════════════════════╗
║          CANDIDATE SCREENING SUMMARY                 ║
╚══════════════════════════════════════════════════════╝

📋 Personal Information:
   • Name: {candidate_data.get('name', 'N/A')}
   • Email: {candidate_data.get('email', 'N/A')}
   • Phone: {candidate_data.get('phone', 'N/A')}
   • Location: {candidate_data.get('location', 'N/A')}

💼 Professional Details:
   • Experience: {candidate_data.get('experience', 'N/A')} years
   • Position: {candidate_data.get('position', 'N/A')}

🛠️ Tech Stack:
   {self._format_tech_stack(candidate_data.get('tech_stack', []))}

📝 Technical Assessment:
   {self._format_qa_pairs(candidate_data.get('qa_pairs', []))}

⏰ Screening Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
        return summary
    
    def _format_tech_stack(self, tech_stack: List[str]) -> str:
        """Format tech stack for display"""
        if not tech_stack:
            return "   • Not specified"
        return "\n   ".join([f"• {tech}" for tech in tech_stack])
    
    def _format_qa_pairs(self, qa_pairs: List[Dict]) -> str:
        """Format Q&A pairs for display"""
        if not qa_pairs:
            return "   • No questions answered"
        
        formatted = []
        for i, qa in enumerate(qa_pairs, 1):
            formatted.append(f"\n   Q{i}: {qa.get('question', 'N/A')}")
            formatted.append(f"   A{i}: {qa.get('answer', 'N/A')}\n")
        return "\n".join(formatted)
