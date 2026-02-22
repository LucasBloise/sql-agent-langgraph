"""LangGraph workflow definition for the SQL agent.

This module defines the StateGraph with:
- Custom tools wrapped in ToolNode
- Conditional routing based on user input
- MemorySaver for persistent checkpointing
- Comprehensive logging of transitions
"""

from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver

from agent.state import AgentState
from agent.tools import ALL_TOOLS
from agent.graph.nodes import agent_node, should_continue


# Initialize the ToolNode with all custom tools
tool_node = ToolNode(ALL_TOOLS)


def create_sql_agent_graph() -> StateGraph:
    """Create and configure the SQL agent StateGraph.
    
    The graph structure:
    ```
    START → agent_node → [tools → agent_node] → END
                  ↓
                 END (if no tool calls)
    ```
    
    Returns:
        Configured StateGraph ready for compilation
    """
    # Create the graph with our state schema
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("agent", agent_node)
    workflow.add_node("tools", tool_node)
    
    # Set entry point
    workflow.set_entry_point("agent")
    
    # Add conditional edges from agent
    workflow.add_conditional_edges(
        "agent",
        should_continue,
        {
            "tools": "tools",
            "end": END
        }
    )
    
    # Add edge from tools back to agent
    workflow.add_edge("tools", "agent")
    
    return workflow


def compile_agent_graph() -> StateGraph:
    """Compile the agent graph with MemorySaver checkpointing.
    
    Returns:
        Compiled StateGraph with checkpointing enabled
    """
    workflow = create_sql_agent_graph()
    
    # Create memory saver for persistent state
    memory = MemorySaver()
    
    # Compile with checkpointing
    app = workflow.compile(checkpointer=memory)
    
    return app


# Create the compiled application
app = compile_agent_graph()
