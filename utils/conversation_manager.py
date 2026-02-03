"""
Conversation Manager - Core state management for hiring assistant
Implements state machine for conversation flow and context handling
"""

from enum import Enum
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime


class ConversationState(Enum):
    """Enumeration of conversation states"""
    GREETING = "greeting"
    COLLECT_NAME = "collect_name"
    COLLECT_EMAIL = "collect_email"
    COLLECT_PHONE = "collect_phone"
    COLLECT_EXPERIENCE = "collect_experience"
    COLLECT_POSITION = "collect_position"
    COLLECT_LOCATION = "collect_location"
    COLLECT_TECH_STACK = "collect_tech_stack"
    GENERATE_QUESTIONS = "generate_questions"
    ASK_QUESTIONS = "ask_questions"
    CLOSING = "closing"
    ENDED = "ended"


@dataclass
class CandidateData:
    """Data model for candidate information"""
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    experience: Optional[float] = None
    position: Optional[str] = None
    location: Optional[str] = None
    tech_stack: List[str] = field(default_factory=list)
    technical_questions: List[Dict[str, str]] = field(default_factory=list)
    qa_pairs: List[Dict[str, str]] = field(default_factory=list)
    current_question_index: int = 0
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for storage"""
        return {
            'name': self.name,
            'email': self.email,
            'phone': self.phone,
            'experience': self.experience,
            'position': self.position,
            'location': self.location,
            'tech_stack': self.tech_stack,
            'qa_pairs': self.qa_pairs
        }
    
    def is_info_complete(self) -> bool:
        """Check if all basic information is collected"""
        return all([
            self.name,
            self.email,
            self.phone,
            self.experience is not None,
            self.position,
            self.location,
            self.tech_stack
        ])


class ConversationManager:
    """Manages conversation state and flow"""
    
    def __init__(self):
        """Initialize conversation manager"""
        self.state = ConversationState.GREETING
        self.candidate = CandidateData()
        self.conversation_history: List[Dict[str, str]] = []
        self.retry_count = 0
        self.max_retries = 3
        self.start_time = datetime.now()
    
    def add_message(self, role: str, content: str):
        """Add message to conversation history"""
        self.conversation_history.append({
            'role': role,
            'content': content,
            'timestamp': datetime.now().isoformat()
        })
    
    def get_next_state(self) -> ConversationState:
        """Determine next conversation state based on current state"""
        state_flow = {
            ConversationState.GREETING: ConversationState.COLLECT_NAME,
            ConversationState.COLLECT_NAME: ConversationState.COLLECT_EMAIL,
            ConversationState.COLLECT_EMAIL: ConversationState.COLLECT_PHONE,
            ConversationState.COLLECT_PHONE: ConversationState.COLLECT_EXPERIENCE,
            ConversationState.COLLECT_EXPERIENCE: ConversationState.COLLECT_POSITION,
            ConversationState.COLLECT_POSITION: ConversationState.COLLECT_LOCATION,
            ConversationState.COLLECT_LOCATION: ConversationState.COLLECT_TECH_STACK,
            ConversationState.COLLECT_TECH_STACK: ConversationState.GENERATE_QUESTIONS,
            ConversationState.GENERATE_QUESTIONS: ConversationState.ASK_QUESTIONS,
            ConversationState.ASK_QUESTIONS: ConversationState.CLOSING,
            ConversationState.CLOSING: ConversationState.ENDED,
        }
        return state_flow.get(self.state, ConversationState.ENDED)
    
    def advance_state(self):
        """Move to next conversation state"""
        self.state = self.get_next_state()
        self.retry_count = 0
    
    def should_ask_next_question(self) -> bool:
        """Check if there are more questions to ask"""
        return (self.candidate.current_question_index < 
                len(self.candidate.technical_questions))
    
    def get_current_question(self) -> Optional[Dict[str, str]]:
        """Get current technical question"""
        if self.should_ask_next_question():
            return self.candidate.technical_questions[
                self.candidate.current_question_index
            ]
        return None
    
    def record_answer(self, answer: str):
        """Record answer to current question"""
        current_q = self.get_current_question()
        if current_q:
            self.candidate.qa_pairs.append({
                'question': current_q['question'],
                'technology': current_q['technology'],
                'answer': answer,
                'timestamp': datetime.now().isoformat()
            })
            self.candidate.current_question_index += 1
    
    def get_prompt_for_state(self) -> str:
        """Get appropriate prompt based on current state"""
        prompts = {
            ConversationState.COLLECT_NAME: "May I have your full name?",
            ConversationState.COLLECT_EMAIL: "What's your email address?",
            ConversationState.COLLECT_PHONE: "Please provide your phone number (include country code):",
            ConversationState.COLLECT_EXPERIENCE: "How many years of professional experience do you have?",
            ConversationState.COLLECT_POSITION: "What position(s) are you interested in?",
            ConversationState.COLLECT_LOCATION: "What's your current location (City, Country)?",
            ConversationState.COLLECT_TECH_STACK: "Please list your tech stack (programming languages, frameworks, tools) separated by commas:",
        }
        return prompts.get(self.state, "")
    
    def reset_for_retry(self):
        """Reset state for retry attempt"""
        self.retry_count += 1
    
    def can_retry(self) -> bool:
        """Check if retry is allowed"""
        return self.retry_count < self.max_retries
    
    def get_conversation_duration(self) -> float:
        """Get conversation duration in minutes"""
        return (datetime.now() - self.start_time).total_seconds() / 60
    
    def get_context_summary(self) -> str:
        """Generate summary of collected information for context"""
        parts = []
        if self.candidate.name:
            parts.append(f"Name: {self.candidate.name}")
        if self.candidate.position:
            parts.append(f"Position: {self.candidate.position}")
        if self.candidate.experience:
            parts.append(f"Experience: {self.candidate.experience} years")
        if self.candidate.tech_stack:
            parts.append(f"Tech Stack: {', '.join(self.candidate.tech_stack)}")
        
        return " | ".join(parts) if parts else "No information collected yet"
