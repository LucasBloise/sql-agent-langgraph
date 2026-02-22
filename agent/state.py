"""State schema definitions for the LangGraph SQL agent."""

from typing import Annotated, Any, TypedDict
from langgraph.graph import add_messages


class AgentState(TypedDict):
    """State schema for the SQL agent workflow.
    
    Attributes:
        messages: Conversation history with automatic message aggregation
        query_type: Classification of the current query ('schema', 'data', 'analysis')
        sql_query: The current SQL query being executed
        query_result: Results from the last query execution
        iteration_count: Number of iterations to prevent infinite loops
        logs: List of transition and execution logs
        error: Error message if any operation failed
    """
    messages: Annotated[list, add_messages]
    query_type: str
    sql_query: str
    query_result: Any
    iteration_count: int
    logs: list[str]
    error: str
