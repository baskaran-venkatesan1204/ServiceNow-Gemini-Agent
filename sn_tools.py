import os
import requests
from dotenv import load_dotenv

load_dotenv()

# Setup credentials from our .env file
INSTANCE = os.getenv("SN_INSTANCE")
USER = os.getenv("SN_USERNAME")
PWD = os.getenv("SN_PASSWORD")

def get_latest_incidents():
    """Fetches the 4 most recent active incidents from ServiceNow."""
    url = f"{INSTANCE}/api/now/table/incident"
    # Query: active is true, order by created date descending, limit to 4
    params = {
        "sysparm_query": "active=true^ORDERBYDESCsys_created_on",
        "sysparm_limit": "4"
    }
    
    response = requests.get(
        url,
        auth=(USER, PWD),
        headers={"Accept": "application/json"}
    )
    
    if response.status_code == 200:
        data = response.json()["result"]
        # Simplify the data so the AI doesn't get overwhelmed with JSON
        # Added sys_id as it's required for updating incidents later
        return [{"sys_id": i["sys_id"], "number": i["number"], "short_description": i["short_description"], "priority": i["priority"]} for i in data]
    else:
        return f"Error connecting to ServiceNow: {response.status_code}"

def create_incident(short_description: str, description: str = ""):
    """Creates a new incident in ServiceNow.
    
    Args:
        short_description: A brief summary of the incident.
        description: Detailed description of the incident.
    """
    url = f"{INSTANCE}/api/now/table/incident"
    payload = {"short_description": short_description, "description": description}
    
    response = requests.post(
        url,
        auth=(USER, PWD),
        headers={"Accept": "application/json", "Content-Type": "application/json"},
        json=payload
    )
    
    if response.status_code == 201:
        data = response.json()["result"]
        return f"Incident created successfully. Number: {data['number']}, Sys ID: {data['sys_id']}"
    return f"Error creating incident: {response.status_code} - {response.text}"

def update_incident(sys_id: str, work_notes: str = "", state: str = ""):
    """Updates an existing incident in ServiceNow using its sys_id.
    
    Args:
        sys_id: The unique sys_id of the incident to update.
        work_notes: Notes to add to the incident's work notes.
        state: The state value to change the incident to (e.g., '2' for In Progress, '6' for Resolved).
    """
    url = f"{INSTANCE}/api/now/table/incident/{sys_id}"
    payload = {k: v for k, v in {"work_notes": work_notes, "state": state}.items() if v}
        
    response = requests.patch(
        url, auth=(USER, PWD), headers={"Accept": "application/json", "Content-Type": "application/json"}, json=payload
    )
    
    if response.status_code == 200:
        data = response.json()["result"]
        return f"Incident updated successfully. Number: {data['number']}"
    return f"Error updating incident: {response.status_code} - {response.text}"
