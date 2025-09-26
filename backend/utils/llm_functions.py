import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")))
from config import client
from langchain_core.messages import HumanMessage

def clean(text):
    try:
        prompt = f"""
                  You are a professional writing assistant. Your task is to correct any spelling, grammar, punctuation, and formatting errors in the text provided below. DO NOT change the structure, sentence order, or meaning. Maintain bullet points, headings, numbered lists, and original formatting.

                Fix only:
                - Spelling errors
                - Grammar mistakes
                - Punctuation
                - Capitalization
                - Sentence clarity (only if absolutely needed)
                - Formatting issues
                - Unnecessary whitespace
                - Inconsistent terminology
                - Minor stylistic improvements (if they enhance clarity without changing meaning)

                DO NOT:
                - Add or remove information
                - Reorder or restructure content
                - Change the tone or formatting style

                Text to fix:
                ---
                {text}
                ---
                """

        response = client.invoke(prompt)
        summary = "".join(str(item) for item in response.content).strip()
        return summary
    except Exception as e:
        return(f"Failed to generate {e}")


from langchain_core.messages import HumanMessage, SystemMessage

def llm_query(ticket: str) -> str:
    """
    Compresses an insurance domain IT ticket into a semantic-searchable query.
    Prioritizes Short Description, intelligently adds Issue/Fix if context is weak.
    """

    prompt = f"""
You are an expert assistant working on IT incident tickets related to **Policy and Claim Management Applications** in the insurance domain.

Your task is to generate a **concise, search-optimized query** suitable for semantic similarity search in a vector database.

👉 Start with the **Short Description** as the context.
👉 If it lacks detail, enrich it with:
- Issue Description
- Fix Description
- Issue Category
- Ticket Type

Make sure context remains FOCUSED on Short Description

❌ DO NOT include:
- Policy numbers
- Ticket IDs or timestamps
- Any user or metadata identifiers
- Date/time info
- Any irrelevant details

✍️ Format:
Return a clean 1–2 sentence summary focusing ONLY on the **core technical problem or fix**.

---

Ticket Fields:
{ticket}
"""

    messages = [
        SystemMessage(content="You compress IT tickets into clean search queries for semantic retrieval."),
        HumanMessage(content=prompt)
    ]

    try:
        response = client.invoke(messages)
        response = str(response.content).strip()
        print(f"Generated Query: {response}")
        return str(response.content).strip()
    except Exception as e:
        return f"Failed to generate query: {e}"

def summary(incident_text: str) -> str:
    try:
        prompt = f"""
You are a professional ITSM incident analyst assistant. Analyze the following incident note and extract the following details accurately:

1. **Problem** – A concise 1–2 line summary of what the issue was.
2. **Resolution** – A concise 1–2 line summary of how the issue was resolved or handled.
3. **Summary** – A detailed paragraph (5–7 lines) summarizing the entire situation in business-friendly language, combining what happened, who was involved, how it was resolved, and any follow-up context if available. Be descriptive, but do not add any assumptions.

The 

Here is the incident note to analyze:
---
{incident_text}
---
"""
        messages = [
        SystemMessage(content="You summarize IT incidents into a single clear paragraph covering the issue, resolution, and key context for end-user understanding."),
        HumanMessage(content=prompt)
    ]

        response = client.invoke(messages)
        return str(response.content).strip()
    except Exception as e:
        return f"Failed to generate query: {e}"
    
def metadata(row: dict) -> str:
    """
    Concatenate short description with selected metadata.
    """
    fields = [
        f"Short Description: {row.get('Short description', '')}",
        f"Close Notes: {row.get('Close notes', '')}",
        f"Assignment Group: {row.get('Assignment group', '')}"
    ]
    return " | ".join(f for f in fields if f)

        

