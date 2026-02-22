"""Logging utilities for the LangGraph SQL agent.

This module provides structured logging for:
- Node transitions
- Tool executions
- State changes
- Error conditions
"""

import logging
import json
from datetime import datetime
from typing import Any, Optional
from agent.state import AgentState


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger("sql_agent")


def log_transition(from_node: str, to_node: str, reason: Optional[str] = None) -> None:
    """Log a transition between nodes in the graph.
    
    Args:
        from_node: Name of the source node
        to_node: Name of the destination node
        reason: Optional reason for the transition
    """
    message = f"TRANSITION: {from_node} → {to_node}"
    if reason:
        message += f" | Reason: {reason}"
    logger.info(message)


def log_tool_execution(tool_name: str, tool_input: dict, tool_output: str) -> None:
    """Log a tool execution event.
    
    Args:
        tool_name: Name of the tool being executed
        tool_input: Input parameters passed to the tool
        tool_output: Output returned by the tool
    """
    logger.info(f"TOOL EXECUTION: {tool_name}")
    logger.info(f"  Input: {json.dumps(tool_input, default=str, indent=2)}")
    # Truncate long outputs
    output_preview = tool_output[:500] + "..." if len(tool_output) > 500 else tool_output
    logger.info(f"  Output: {output_preview}")


def log_state_snapshot(state: AgentState, node_name: str) -> None:
    """Log a snapshot of the current state.
    
    Args:
        state: Current agent state
        node_name: Name of the node where snapshot is taken
    """
    logger.info(f"STATE SNAPSHOT at {node_name}:")
    logger.info(f"  Iteration: {state.get('iteration_count', 0)}")
    logger.info(f"  Query Type: {state.get('query_type', 'unknown')}")
    logger.info(f"  SQL Query: {state.get('sql_query', 'N/A')}")
    logger.info(f"  Error: {state.get('error', 'None')}")
    logger.info(f"  Messages count: {len(state.get('messages', []))}")


def log_error(error_message: str, node_name: str, details: Optional[dict] = None) -> None:
    """Log an error condition.
    
    Args:
        error_message: Description of the error
        node_name: Name of the node where error occurred
        details: Optional additional error details
    """
    logger.error(f"ERROR at {node_name}: {error_message}")
    if details:
        logger.error(f"  Details: {json.dumps(details, default=str, indent=2)}")


def log_routing_decision(decision: str, state: AgentState) -> None:
    """Log a routing decision made by the conditional edge.
    
    Args:
        decision: The routing decision made
        state: Current state that influenced the decision
    """
    logger.info(f"ROUTING DECISION: {decision}")
    logger.info(f"  Based on - Query Type: {state.get('query_type', 'unknown')}, "
                f"Iteration: {state.get('iteration_count', 0)}")


def add_log_entry(state: AgentState, message: str) -> AgentState:
    """Add a log entry to the state's log list.
    
    Args:
        state: Current agent state
        message: Log message to add
        
    Returns:
        Updated state with new log entry
    """
    timestamp = datetime.now().isoformat()
    log_entry = f"[{timestamp}] {message}"
    
    new_logs = state.get("logs", []) + [log_entry]
    
    return {**state, "logs": new_logs}
