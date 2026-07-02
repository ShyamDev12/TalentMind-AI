from typing import TypedDict, Annotated, List, Dict, Any

class AgentState(TypedDict):
    job: Dict[str, Any]
    candidates: List[Dict[str, Any]]
    rankings: List[Dict[str, Any]]
    messages: Annotated[list, "add"]
