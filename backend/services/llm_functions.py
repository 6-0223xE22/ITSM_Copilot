import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import client
import pandas as pd
import json
from typing import List
from langchain.output_parsers.json import SimpleJsonOutputParser

def find_similar_incidents(incidents_df: pd.DataFrame, user_query: str) -> List[str]:
    """
    Simple LLM-based function to find similar incidents from a list of INC numbers based on user query.
    
    Args:
        incidents_df (pd.DataFrame): DataFrame containing incident numbers and their descriptions
        user_query (str): User's query describing the issue
        
    Returns:
        List[str]: List of incident numbers that are similar to the query
    """
    
    # Format incidents for the prompt
    incidents_list = incidents_df

    # Convert DataFrame to dictionary representation
    incidents_json = incidents_list.to_dict('records')

    prompt = f"""Compare this user query with the list of incidents and return ONLY the incident numbers that are similar or relevant.

User Query: "{user_query}"

Available Incidents:
{json.dumps(incidents_json, indent=2)}

Instructions:
- Return ONLY the json of relevant INC numbers
- If an incident's description matches the technical issue or resolution needed, include it
- Return the response in this exact format:
{{
    "similar_incidents": ["INC123", "INC456"]
}}

Remember to include ONLY the incident numbers that are truly relevant to the query."""

    try:
        # Get LLM response
        response = client.invoke(prompt)
        response_content = str(response.content)
        output_parser = SimpleJsonOutputParser()
        parsed_response = output_parser.parse(response_content)
        print("\nProcessed Result:")
        print(json.dumps(parsed_response, indent=2))
        return parsed_response.get("similar_incidents", [])
    except Exception as e:
        print(f"Error finding similar incidents: {e}")
        return []

# Example usage
if __name__ == "__main__":
    # Sample data
    sample_data = {
        'Number': ['INC99688336', 'INC99688337', 'INC99688338'],
        'Short description': [
            'Unable to access VPN connection after password reset',
            'Printer not responding on floor 3',
            'Email synchronization issues with Outlook'
        ]
    }
    
    df = pd.DataFrame(sample_data)
    query = "VPN access problems after password change"
    
    similar_incs = find_similar_incidents(df, query)
    print("\nSimilar Incidents:", similar_incs)