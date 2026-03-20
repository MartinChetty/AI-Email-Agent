from langchain.tools import tool

#Tool 1: Read Email
@tool
def read_email(email_id: str)->str:
    """Read email content by ID"""
    return f"Email content for ID {email_id}: Meeting at 5PM"

#Tool 2: Send Email
@tool 
def send_email(recipient:str, subject:str, body:str)->str:
    """Send an email to recipient"""
    return f"Email sent to {recipient} with subject '{subject}' and body '{body}'"
