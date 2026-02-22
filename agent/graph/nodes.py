"""Node functions for the LangGraph SQL agent workflow.

This module contains the node functions used in the StateGraph:
- agent_node: Main agent processing node
- should_continue: Conditional routing function
- route_by_intent: Intent-based routing function
"""

from typing import Literal

from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, ToolMessage

from agent.state import AgentState
from agent.configuration import model, TOP_K_RESULTS
from agent.tools import ALL_TOOLS, get_database
from agent.prompts import SYSTEM_PROMPT_TEMPLATE
from logger import (
    log_transition, 
    log_tool_execution, 
    log_state_snapshot, 
    log_error,
    log_routing_decision,
    add_log_entry
)


# Bind tools to the model
model_with_tools = model.bind_tools(ALL_TOOLS)


def get_system_prompt() -> str:
    """Get the system prompt for the agent."""
    db = get_database()
    return SYSTEM_PROMPT_TEMPLATE.format(dialect=db.dialect, top_k=TOP_K_RESULTS)


def agent_node(state: AgentState) -> dict:
    """Main agent node that processes messages and decides on actions.
    
    This node:
    1. Analyzes the conversation history
    2. Decides whether to use tools or respond directly
    3. Updates the state with its decision
    
    Args:
        state: Current agent state
        
    Returns:
        State updates from this node
    """
    log_state_snapshot(state, "agent_node")
    
    # Get messages and add system prompt
    messages = state.get("messages", [])
    system_prompt = get_system_prompt()
    
    # Create full message list with system prompt
    full_messages = [SystemMessage(content=system_prompt)] + messages
    
    # Increment iteration counter
    iteration_count = state.get("iteration_count", 0) + 1
    
    # Check for max iterations (prevent infinite loops)
    MAX_ITERATIONS = 10
    if iteration_count > MAX_ITERATIONS:
        log_error("Max iterations reached", "agent_node")
        return {
            "iteration_count": iteration_count,
            "error": "Maximum iterations reached. Please try a simpler query.",
            "logs": state.get("logs", []) + ["Max iterations reached, ending execution."]
        }
    
    # Call the model
    response = model_with_tools.invoke(full_messages)
    
    # Determine query type based on tool calls
    query_type = "unknown"
    if hasattr(response, "tool_calls") and response.tool_calls:
        tool_names = [tc.get("name", "") for tc in response.tool_calls]
        if any("schema" in name.lower() or "list" in name.lower() for name in tool_names):
            query_type = "schema"
        elif any("sql" in name.lower() or "query" in name.lower() for name in tool_names):
            query_type = "data"
        else:
            query_type = "analysis"
    
    # Log the response
    log_transition("agent_node", "router", f"Query type: {query_type}")
    
    return {
        "messages": [response],
        "iteration_count": iteration_count,
        "query_type": query_type,
        "logs": state.get("logs", []) + [f"Agent processed message, iteration {iteration_count}"]
    }


def should_continue(state: AgentState) -> Literal["tools", "end"]:
    """Determine whether to continue to tools or end the conversation.
    
    This is the conditional routing function that decides:
    - If the last message has tool calls → go to tools
    - If there's an error or max iterations → end
    - Otherwise → end (agent has provided final answer)
    
    Args:
        state: Current agent state
        
    Returns:
        Next node to visit: "tools" or "end"
    """
    messages = state.get("messages", [])
    iteration_count = state.get("iteration_count", 0)
    error = state.get("error", "")
    
    # Check for errors or max iterations
    if error or iteration_count > 10:
        decision = "end"
        log_routing_decision(decision, state)
        return "end"
    
    # Check if last message has tool calls
    if messages:
        last_message = messages[-1]
        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            decision = "tools"
            log_routing_decision(decision, state)
            return "tools"
    
    # No tool calls, we're done
    decision = "end"
    log_routing_decision(decision, state)
    return "end"


def route_by_intent(state: AgentState) -> Literal["tools", "end"]:
    """Route based on user intent classification.
    
    This provides additional routing logic based on:
    - Query type classification
    - User input patterns
    - Current state context
    
    Args:
        state: Current agent state
        
    Returns:
        Next node to visit
    """
    query_type = state.get("query_type", "unknown")
    messages = state.get("messages", [])
    
    # Check if user wants to exit
    if messages:
        last_user_message = None
        for msg in reversed(messages):
            if isinstance(msg, HumanMessage):
                last_user_message = msg.content.lower()
                break
        
        if last_user_message:
            exit_keywords = ["exit", "quit", "done", "goodbye", "bye"]
            if any(keyword in last_user_message for keyword in exit_keywords):
                log_routing_decision("end (user exit)", state)
                return "end"
    
    # Route based on query type
    if query_type in ["schema", "data", "analysis"]:
        log_routing_decision(f"tools (query_type: {query_type})", state)
        return "tools"
    
    # Default: check for tool calls
    return should_continue(state)
