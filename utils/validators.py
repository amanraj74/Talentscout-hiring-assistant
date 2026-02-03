"""
Input validation utilities for candidate information
Validates email, phone numbers, and other user inputs
"""

import re
import phonenumbers
from email_validator import validate_email, EmailNotValidError
from typing import Tuple, Optional
from config.settings import settings


class InputValidator:
    """Handles validation of user inputs"""
    
    @staticmethod
    def validate_email(email: str) -> Tuple[bool, str]:
        """
        Validate email address
        
        Args:
            email: Email address to validate
            
        Returns:
            Tuple of (is_valid, message)
        """
        try:
            validated = validate_email(email, check_deliverability=False)
            return True, validated.normalized
        except EmailNotValidError as e:
            return False, f"Invalid email: {str(e)}"
    
    @staticmethod
    def validate_phone(phone: str, region: str = "IN") -> Tuple[bool, str]:
        """
        Validate phone number
        
        Args:
            phone: Phone number to validate
            region: Country code (default: IN for India)
            
        Returns:
            Tuple of (is_valid, formatted_number)
        """
        try:
            parsed = phonenumbers.parse(phone, region)
            if phonenumbers.is_valid_number(parsed):
                formatted = phonenumbers.format_number(
                    parsed, 
                    phonenumbers.PhoneNumberFormat.INTERNATIONAL
                )
                return True, formatted
            return False, "Invalid phone number"
        except phonenumbers.NumberParseException:
            return False, "Could not parse phone number. Please include country code (e.g., +91 for India)"
    
    @staticmethod
    def validate_experience(years: str) -> Tuple[bool, Optional[float]]:
        """
        Validate years of experience
        
        Args:
            years: Years of experience as string
            
        Returns:
            Tuple of (is_valid, parsed_years)
        """
        try:
            exp = float(years)
            if 0 <= exp <= 50:  # Reasonable range
                return True, exp
            return False, None
        except ValueError:
            return False, None
    
    @staticmethod
    def validate_name(name: str) -> Tuple[bool, str]:
        """
        Validate candidate name
        
        Args:
            name: Candidate name
            
        Returns:
            Tuple of (is_valid, message)
        """
        name = name.strip()
        if len(name) < 2:
            return False, "Name must be at least 2 characters"
        if len(name) > 100:
            return False, "Name is too long"
        if not re.match(r"^[a-zA-Z\s.'-]+$", name):
            return False, "Name contains invalid characters"
        return True, name.title()
    
    @staticmethod
    def is_exit_command(text: str) -> bool:
        """
        Check if user wants to exit
        
        Args:
            text: User input
            
        Returns:
            Boolean indicating if exit keyword detected
        """
        return text.lower().strip() in settings.EXIT_KEYWORDS
