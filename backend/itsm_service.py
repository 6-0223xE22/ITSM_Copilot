"""
ITSM CoPilot service for generating responses using the Orchestrator
"""
import os
import sys
from typing import Tuple, Dict, Any, Union

# Add backend directory to path to ensure proper imports
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

# Import the orchestrator process_query function
from orchestrator import process_query


class ITSMCoPilotService:
    """Service to handle ITSM assistant responses using the orchestrator"""
    
    def __init__(self):
        """Initialize the ITSM CoPilot service"""
        pass
    
    def generate_response(self, user_query: str) -> Tuple[Union[str, Dict[str, str]], str]:
        """
        Generate assistant response based on user query
        
        Parameters:
            user_query: The user's query text
            
        Returns: 
            Tuple[Union[str, Dict[str, str]], str]: (content, content_type)
            
        Content types can be:
        - "text": Plain text response (this is the only type currently supported by the database)
        """
        # Get response from orchestrator
        try:
            orchestrator_response = process_query(user_query)
            
            # Process the response based on return_type
            return_type = orchestrator_response.get("return_type", "text")
            status = orchestrator_response.get("status", "error")
            
            if status == "error":
                # For errors, just return the error message as text
                error_message = orchestrator_response.get("answer", "An error occurred")
                # Ensure we're returning a string, not a dict
                if isinstance(error_message, dict):
                    import json
                    return f"Error: {json.dumps(error_message)}", "text"
                return error_message, "text"
        except Exception as e:
            import logging
            import json
            logging.error(f"Error in generate_response: {str(e)}")
            error_msg = f"An error occurred while processing your request: {str(e)}"
            return error_msg, "text"
        
        # Process based on return_type - but always return "text" as the content_type
        if return_type == "text" or return_type == "markdown":
            # Simple text or markdown response - treat as text
            answer = orchestrator_response.get("answer", "")
            # Check if the answer is wrapped in code fences and remove them
            if isinstance(answer, str):
                if answer.startswith("```") and "```" in answer[3:]:
                    # Find the first newline to skip the language identifier line
                    first_newline = answer.find("\n")
                    if first_newline > 0:
                        # Remove opening fence line and closing fence
                        answer = answer[first_newline:].rstrip("```").strip()
                
                # Check if the content is markdown and set proper content type
                if return_type == "markdown":
                    # Just return the markdown text as-is
                    return answer, "text"
                    
            return answer, "text"  # Always use "text" content_type
        
        elif return_type == "csv" or return_type == "markdown_and_csv":
            # CSV data with optional text message
            answer = orchestrator_response.get("answer", "")
            csv_data = orchestrator_response.get("csv", "")
            count_message = orchestrator_response.get("count_message", "")
            
            # Clean up markdown if present
            if isinstance(answer, str):
                if answer.startswith("```") and "```" in answer[3:]:
                    # Find the first newline to skip the language identifier line
                    first_newline = answer.find("\n")
                    if first_newline > 0:
                        # Remove opening fence line and closing fence
                        answer = answer[first_newline:].rstrip("```").strip()
            
            # Prepare the combined response as plain text
            if csv_data:
                text_part = f"{answer}\n\n{count_message}\n\nCSV Data:\n{csv_data}" if count_message else f"{answer}\n\nCSV Data:\n{csv_data}"
            else:
                text_part = f"{answer}\n\n{count_message}" if count_message else answer
            
            return text_part, "text"  # Always use "text" content_type
        
        else:
            # Default fallback - just return the answer as plain text
            answer = orchestrator_response.get("answer", "")
            return str(answer), "text"


# Global service instance
itsm_service = ITSMCoPilotService()
