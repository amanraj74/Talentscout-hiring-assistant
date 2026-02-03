"""
TalentScout Hiring Assistant - Main Application
An intelligent chatbot for initial candidate screening
"""

import streamlit as st
from groq import Groq
import json
from typing import Optional, Dict, Any
from datetime import datetime
import re
import random

# Import our modules
from config.settings import settings
from utils.conversation_manager import ConversationManager, ConversationState
from utils.validators import InputValidator
from utils.data_handler import DataHandler
from prompts.system_prompts import SystemPrompts, ResponseTemplates
from prompts.question_generator import QuestionGenerator


# Page Configuration
st.set_page_config(
    page_title="TalentScout Hiring Assistant",
    page_icon="🎯",
    layout="centered",
    initial_sidebar_state="collapsed"
)


class HiringAssistant:
    """Main application class for the hiring assistant"""
    
    def __init__(self):
        """Initialize the hiring assistant"""
        self.initialize_session_state()
        self.groq_client = Groq(api_key=settings.GROQ_API_KEY)
        self.data_handler = DataHandler()
        self.validator = InputValidator()
    
    def initialize_session_state(self):
        """Initialize Streamlit session state variables"""
        if 'conversation_manager' not in st.session_state:
            st.session_state.conversation_manager = ConversationManager()
        
        if 'messages' not in st.session_state:
            st.session_state.messages = []
        
        if 'awaiting_input' not in st.session_state:
            st.session_state.awaiting_input = True
        
        if 'chat_started' not in st.session_state:
            st.session_state.chat_started = False
        
        if 'current_prompt' not in st.session_state:
            st.session_state.current_prompt = ""
    
    def load_custom_css(self):
        """Load custom CSS styling"""
        try:
            with open('assets/styles.css') as f:
                st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)
        except FileNotFoundError:
            pass  # CSS file not found, use default styling
    
    def get_llm_response(self, prompt: str, system_prompt: str = None) -> str:
        """
        Get response from Groq LLM with better error handling

        Args:
            prompt: User prompt
            system_prompt: System instruction for the model

        Returns:
            Model response text
        """
        try:
            if system_prompt is None:
                system_prompt = SystemPrompts.MAIN_SYSTEM_PROMPT

            # Debug: Print what we're sending (remove after testing)
            print(f"\n=== DEBUG ===")
            print(f"Sending to Groq API...")
            print(f"Model: {settings.GROQ_MODEL}")
            print(f"Prompt length: {len(prompt)}")

            response = self.groq_client.chat.completions.create(
                model=settings.GROQ_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=500,
                top_p=0.9
            )

            result = response.choices[0].message.content.strip()
            print(f"Response received: {len(result)} characters")
            print(f"=============\n")

            return result

        except Exception as e:
            error_msg = str(e)
            print(f"\n=== ERROR ===")
            print(f"Error type: {type(e).__name__}")
            print(f"Error message: {error_msg}")
            print(f"=============\n")

            # Show error to user in Streamlit
            st.error(f"⚠️ API Error: {error_msg}")

            # Return fallback response based on context
            if "greeting" in prompt.lower():
                return "Hello! Welcome to TalentScout. I'm here to help screen your candidacy for tech positions. This will take about 5-10 minutes. Ready to get started?"
            elif "closing" in prompt.lower():
                return "Thank you for completing the screening! Our team will review your profile and get back to you within 3-5 business days. For questions, email careers@talentscout.com"
            else:
                return "I understand. Let's continue with the next step."
    
    def display_header(self):
        """Display application header"""
        st.markdown("""
        <div class="main-header">
            <h1>🎯 TalentScout Hiring Assistant</h1>
            <p>Your AI-Powered Technical Screening Partner</p>
        </div>
        """, unsafe_allow_html=True)
    
    def display_progress(self):
        """Display conversation progress"""
        cm = st.session_state.conversation_manager
        
        # Define progress stages
        stages = {
            ConversationState.GREETING: 0,
            ConversationState.COLLECT_NAME: 10,
            ConversationState.COLLECT_EMAIL: 20,
            ConversationState.COLLECT_PHONE: 30,
            ConversationState.COLLECT_EXPERIENCE: 40,
            ConversationState.COLLECT_POSITION: 50,
            ConversationState.COLLECT_LOCATION: 60,
            ConversationState.COLLECT_TECH_STACK: 70,
            ConversationState.GENERATE_QUESTIONS: 75,
            ConversationState.ASK_QUESTIONS: 85,
            ConversationState.CLOSING: 95,
            ConversationState.ENDED: 100
        }
        
        progress = stages.get(cm.state, 0)
        
        col1, col2 = st.columns([3, 1])
        with col1:
            st.progress(progress / 100)
        with col2:
            st.markdown(f"**{progress}%**")
        
        # Show current stage
        stage_names = {
            ConversationState.GREETING: "Welcome",
            ConversationState.COLLECT_NAME: "Basic Info",
            ConversationState.COLLECT_EMAIL: "Contact Details",
            ConversationState.COLLECT_PHONE: "Contact Details",
            ConversationState.COLLECT_EXPERIENCE: "Professional Info",
            ConversationState.COLLECT_POSITION: "Professional Info",
            ConversationState.COLLECT_LOCATION: "Professional Info",
            ConversationState.COLLECT_TECH_STACK: "Technical Profile",
            ConversationState.GENERATE_QUESTIONS: "Preparing Assessment",
            ConversationState.ASK_QUESTIONS: "Technical Assessment",
            ConversationState.CLOSING: "Wrapping Up",
            ConversationState.ENDED: "Complete"
        }
        
        stage_name = stage_names.get(cm.state, "In Progress")
        st.markdown(f"<p style='text-align: center; color: #667eea; font-weight: 600;'>Stage: {stage_name}</p>", unsafe_allow_html=True)
    
    def display_chat_history(self):
        """Display chat message history"""
        for message in st.session_state.messages:
            role = message["role"]
            content = message["content"]
            
            if role == "assistant":
                st.markdown(f"""
                <div class="chat-message assistant-message">
                    <strong>🤖 Assistant:</strong><br>{content}
                </div>
                """, unsafe_allow_html=True)
            elif role == "user":
                st.markdown(f"""
                <div class="chat-message user-message">
                    <strong>👤 You:</strong><br>{content}
                </div>
                """, unsafe_allow_html=True)
            elif role == "system":
                st.markdown(f"""
                <div class="chat-message system-message">
                    {content}
                </div>
                """, unsafe_allow_html=True)
    
    def add_message(self, role: str, content: str):
        """Add message to chat history"""
        st.session_state.messages.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })
        st.session_state.conversation_manager.add_message(role, content)
    
    def generate_greeting(self) -> str:
        """Generate initial greeting"""
        greeting = self.get_llm_response(
            "Generate a greeting for the candidate",
            SystemPrompts.GREETING_PROMPT
        )
        return greeting

    def process_user_input(self, user_input: str):
        """
        Process user input based on current conversation state
        
        Args:
            user_input: User's text input
        """
        cm = st.session_state.conversation_manager
        
        # Check for exit command
        if self.validator.is_exit_command(user_input):
            self.handle_exit()
            return
        
        # Add user message to history
        self.add_message("user", user_input)
        
        # Process based on current state
        if cm.state == ConversationState.GREETING:
            # After greeting, just acknowledge and move to name collection
            self.handle_greeting_response(user_input)
            return  # Important: Don't process this input further
        
        elif cm.state == ConversationState.COLLECT_NAME:
            self.handle_name_input(user_input)
        
        elif cm.state == ConversationState.COLLECT_EMAIL:
            self.handle_email_input(user_input)
        
        elif cm.state == ConversationState.COLLECT_PHONE:
            self.handle_phone_input(user_input)
        
        elif cm.state == ConversationState.COLLECT_EXPERIENCE:
            self.handle_experience_input(user_input)
        
        elif cm.state == ConversationState.COLLECT_POSITION:
            self.handle_position_input(user_input)
        
        elif cm.state == ConversationState.COLLECT_LOCATION:
            self.handle_location_input(user_input)
        
        elif cm.state == ConversationState.COLLECT_TECH_STACK:
            self.handle_tech_stack_input(user_input)
        
        elif cm.state == ConversationState.ASK_QUESTIONS:
            self.handle_question_answer(user_input)
    
    def handle_greeting_response(self, user_input: str):
        """Handle user response to greeting"""
        cm = st.session_state.conversation_manager
        
        # Don't process the greeting response as name
        # Just acknowledge and ask for name
        cm.advance_state()  # Move to COLLECT_NAME state
        
        # Now explicitly ask for name
        response = "Great! Let's get started. " + cm.get_prompt_for_state()
        self.add_message("assistant", response)
    
    def handle_name_input(self, user_input: str):
        """Handle name input with validation"""
        cm = st.session_state.conversation_manager
        is_valid, result = self.validator.validate_name(user_input)
        
        if is_valid:
            cm.candidate.name = result
            cm.advance_state()
            response = f"Nice to meet you, {result}! {cm.get_prompt_for_state()}"
            self.add_message("assistant", response)
        else:
            if cm.can_retry():
                response = f"I need a valid name. {result}. Please provide your full name (e.g., John Doe):"
                self.add_message("assistant", response)
                cm.reset_for_retry()
            else:
                cm.candidate.name = user_input
                cm.advance_state()
                self.add_message("assistant", cm.get_prompt_for_state())
    
    def handle_email_input(self, user_input: str):
        """Handle email input with validation"""
        cm = st.session_state.conversation_manager
        is_valid, result = self.validator.validate_email(user_input)
        
        if is_valid:
            cm.candidate.email = result
            cm.advance_state()
            response = f"Perfect! {cm.get_prompt_for_state()}"
            self.add_message("assistant", response)
        else:
            if cm.can_retry():
                response = f"That doesn't look like a valid email. Please provide it in format: name@domain.com"
                self.add_message("assistant", response)
                cm.reset_for_retry()
            else:
                cm.candidate.email = user_input
                cm.advance_state()
                self.add_message("assistant", cm.get_prompt_for_state())
    
    def handle_phone_input(self, user_input: str):
        """Handle phone input with validation"""
        cm = st.session_state.conversation_manager
        is_valid, result = self.validator.validate_phone(user_input, region="IN")
        
        if is_valid:
            cm.candidate.phone = result
            cm.advance_state()
            response = f"Thank you! {cm.get_prompt_for_state()}"
            self.add_message("assistant", response)
        else:
            if cm.can_retry():
                response = f"Invalid phone number. Please include country code. Example: +91 9876543210"
                self.add_message("assistant", response)
                cm.reset_for_retry()
            else:
                cm.candidate.phone = user_input
                cm.advance_state()
                self.add_message("assistant", cm.get_prompt_for_state())
    
    def handle_experience_input(self, user_input: str):
        """Handle experience input with validation"""
        cm = st.session_state.conversation_manager
        is_valid, result = self.validator.validate_experience(user_input)
        
        if is_valid:
            cm.candidate.experience = result
            cm.advance_state()
            response = f"Great, {result} years of experience! {cm.get_prompt_for_state()}"
            self.add_message("assistant", response)
        else:
            if cm.can_retry():
                response = f"Please provide years as a number (e.g., 3 or 3.5):"
                self.add_message("assistant", response)
                cm.reset_for_retry()
            else:
                cm.candidate.experience = 0
                cm.advance_state()
                self.add_message("assistant", cm.get_prompt_for_state())
    
    def handle_position_input(self, user_input: str):
        """Handle position input"""
        cm = st.session_state.conversation_manager
        cm.candidate.position = user_input.strip()
        cm.advance_state()
        response = f"Excellent! {cm.get_prompt_for_state()}"
        self.add_message("assistant", response)
    
    def handle_location_input(self, user_input: str):
        """Handle location input"""
        cm = st.session_state.conversation_manager
        cm.candidate.location = user_input.strip()
        cm.advance_state()
        response = f"Perfect! {cm.get_prompt_for_state()}"
        self.add_message("assistant", response)
    
    def handle_tech_stack_input(self, user_input: str):
        """Handle tech stack input and generate questions"""
        cm = st.session_state.conversation_manager
        
        # Simple parsing - split by comma
        import re
        tech_stack = [t.strip() for t in re.split(r'[,;]', user_input) if t.strip()]
        
        if not tech_stack:
            tech_stack = [user_input.strip()]
            
        cm.candidate.tech_stack = tech_stack
        
        # Generate technical questions
        questions = QuestionGenerator.generate_questions(tech_stack)
        cm.candidate.technical_questions = questions
        
        # Transition message
        tech_list = ", ".join(tech_stack[:3])
        if len(tech_stack) > 3:
            tech_list += f" and {len(tech_stack)-3} more"
            
        transition = f"Impressive! You've listed: {tech_list}. I'll now ask you {len(questions)} technical questions. Answer to the best of your ability - there are no wrong answers, I'm just assessing your knowledge. Ready?"
        
        self.add_message("assistant", transition)
        cm.state = ConversationState.ASK_QUESTIONS
        
        # Ask first question
        self.ask_next_question()
    
    def ask_next_question(self):
        """Ask the next technical question"""
        cm = st.session_state.conversation_manager
        
        if cm.should_ask_next_question():
            current_q = cm.get_current_question()
            question_text = f"**Question {cm.candidate.current_question_index + 1}/{len(cm.candidate.technical_questions)}** ({current_q['technology']})\n\n{current_q['question']}"
            self.add_message("assistant", question_text)
        else:
            # All questions answered, move to closing
            self.handle_closing()
    
    def handle_question_answer(self, user_input: str):
        """Handle answer to technical question"""
        cm = st.session_state.conversation_manager
        
        # Record the answer
        cm.record_answer(user_input)
        
        # Simple acknowledgment
        acknowledgments = [
            "Thank you for that answer!",
            "I appreciate your response!",
            "Good, thanks for sharing!",
            "Understood, thank you!",
            "Great, moving forward!"
        ]
        
        import random
        acknowledgment = random.choice(acknowledgments)
        self.add_message("assistant", acknowledgment)
        
        # Ask next question or close
        if cm.should_ask_next_question():
            self.ask_next_question()
        else:
            self.handle_closing()
    
    def handle_closing(self):
        """Handle conversation closing"""
        cm = st.session_state.conversation_manager
        
        # Save candidate data
        success = self.data_handler.save_candidate(cm.candidate.to_dict())
        
        # Generate closing message
        closing_msg = self.get_llm_response(
            "Generate closing message",
            SystemPrompts.CLOSING_PROMPT
        )
        self.add_message("assistant", closing_msg)
        
        # Show summary
        summary = self.data_handler.export_candidate_summary(cm.candidate.to_dict())
        self.add_message("system", "📊 **Screening Summary Generated**")
        
        with st.expander("📋 View Your Screening Summary"):
            st.code(summary, language=None)
        
        # Mark as ended
        cm.state = ConversationState.ENDED
        st.session_state.awaiting_input = False
        
        # Success message
        if success:
            st.success("✅ Your information has been securely saved!")
        
        st.balloons()
    
    def handle_exit(self):
        """Handle user exit request"""
        self.add_message("system", "⚠️ Session ended by user")
        self.add_message("assistant", ResponseTemplates.EXIT_CONFIRMATION)
        st.session_state.conversation_manager.state = ConversationState.ENDED
        st.session_state.awaiting_input = False
    
    def run(self):
        """Main application run loop"""
        # Load custom CSS
        self.load_custom_css()
        
        # Display header
        self.display_header()
        
        # Show progress
        if st.session_state.chat_started:
            self.display_progress()
        
        # Chat container
        st.markdown('<div class="chat-container">', unsafe_allow_html=True)
        
        # Display chat history
        self.display_chat_history()
        
        # Start conversation if not started
        if not st.session_state.chat_started:
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                if st.button("🚀 Start Screening", use_container_width=True):
                    st.session_state.chat_started = True
                    greeting = self.generate_greeting()
                    self.add_message("assistant", greeting)
                    
                    # Important: Set state to COLLECT_NAME, not GREETING
                    st.session_state.conversation_manager.state = ConversationState.COLLECT_NAME
                    
                    # Immediately ask for name
                    name_prompt = st.session_state.conversation_manager.get_prompt_for_state()
                    self.add_message("assistant", name_prompt)
                    
                    st.rerun()
        
        # User input (only if conversation active and not ended)
        elif (st.session_state.awaiting_input and 
              st.session_state.conversation_manager.state != ConversationState.ENDED):
            
            user_input = st.chat_input("Type your response here...")
            
            if user_input:
                self.process_user_input(user_input)
                st.rerun()
        
        # End state options
        elif st.session_state.conversation_manager.state == ConversationState.ENDED:
            st.markdown("---")
            col1, col2 = st.columns(2)
            with col1:
                if st.button("🔄 New Screening", use_container_width=True):
                    # Reset everything
                    for key in list(st.session_state.keys()):
                        del st.session_state[key]
                    st.rerun()
            with col2:
                if st.button("📊 View All Candidates", use_container_width=True):
                    candidates = self.data_handler.get_all_candidates()
                    st.json(candidates)
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Footer
        st.markdown("---")
        st.markdown(
            "<p style='text-align: center; color: #888;'>Powered by Groq AI | Built with ❤️ for TalentScout</p>",
            unsafe_allow_html=True
        )


# Main execution
if __name__ == "__main__":
    try:
        settings.validate()
        app = HiringAssistant()
        app.run()
    except ValueError as e:
        st.error(f"⚠️ Configuration Error: {str(e)}")
        st.info("Please ensure your .env file contains a valid GROQ_API_KEY")