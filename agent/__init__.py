"""SQL Agent package built with LangGraph.

This package provides a SQL agent with:
- Custom tools for database interaction
- LangGraph StateGraph workflow
- Persistent checkpointing with MemorySaver
- Comprehensive logging

Main exports:
- create_sql_agent: Create a compiled SQL agent
- run_agent_query: Run a single query through the agent
- run_interactive_session: Start an interactive session
- AgentState: State schema for the agent
"""

from langgraph.graph.state import CompiledStateGraph
from langchain_core.messages import HumanMessage

from agent.state import AgentState
from agent.configuration import model, DB_URI, DB_URL, DB_LOCAL_PATH, TOP_K_RESULTS, THREAD_ID
from agent.tools import ALL_TOOLS, get_database
from agent.graph import compile_agent_graph, create_sql_agent_graph, app
from logger import log_transition, log_state_snapshot


def create_sql_agent(db=None, top_k: int = 5) -> CompiledStateGraph:
    """Create and configure the SQL agent using LangGraph.
    
    This function creates a LangGraph-based agent with:
    - Custom tools (schema_inspector, sql_executor, list_tables)
    - ToolNode for unified tool execution
    - Conditional routing based on user input
    - MemorySaver for persistent checkpointing
    - Comprehensive logging
    
    Args:
        db: SQLDatabase instance (optional, kept for API compatibility)
        top_k: Maximum number of results to return in queries
        
    Returns:
        Compiled StateGraph ready for execution
    """
    # Compile and return the agent graph
    agent = compile_agent_graph()
    
    print("\nLangGraph SQL Agent initialized with:")
    print("  - Custom tools: schema_inspector, sql_executor, list_tables")
    print("  - ToolNode for unified tool execution")
    print("  - Conditional routing based on user intent")
    print("  - MemorySaver for persistent checkpointing")
    print("  - Comprehensive transition logging")
    print()
    
    return agent


def run_agent_query(
    agent: CompiledStateGraph, 
    question: str, 
    thread_id: str = "1"
) -> None:
    """Run a query through the LangGraph agent and stream results.
    
    This function executes the agent workflow with:
    - Persistent state via MemorySaver
    - Streaming output for real-time feedback
    - Comprehensive logging of all transitions
    
    Args:
        agent: The compiled LangGraph agent
        question: User question to ask
        thread_id: Thread ID for conversation tracking (enables multi-turn conversations)
    """
    config = {"configurable": {"thread_id": thread_id}}
    
    print(f"\n{'='*60}")
    print(f"Processing query (thread: {thread_id})")
    print(f"{'='*60}\n")
    
    # Stream the agent execution
    for step in agent.stream(
        {"messages": [HumanMessage(content=question)]},
        stream_mode="values",
        config=config,
    ):
        # Log state snapshot
        log_state_snapshot(step, "stream_output")
        
        # Print the last message
        if "messages" in step and step["messages"]:
            last_message = step["messages"][-1]
            last_message.pretty_print()
        
        # Print any logs from state
        if "logs" in step and step["logs"]:
            for log_entry in step["logs"][-1:]:  # Only show new logs
                print(f"[LOG] {log_entry}")
    
    print(f"\n{'='*60}")
    print("Query completed")
    print(f"{'='*60}\n")


def run_interactive_session(agent: CompiledStateGraph, thread_id: str = "1") -> None:
    """Run an interactive session with the SQL agent.
    
    This demonstrates the persistent state feature - the agent
    remembers the conversation context across multiple queries.
    
    Args:
        agent: The compiled LangGraph agent
        thread_id: Thread ID for conversation tracking
    """
    config = {"configurable": {"thread_id": thread_id}}
    
    print("\n" + "="*60)
    print("Interactive SQL Agent Session")
    print("Type 'exit' or 'quit' to end the session")
    print("="*60 + "\n")
    
    while True:
        try:
            user_input = input("\nYour question: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() in ["exit", "quit", "done"]:
                print("\nEnding session. Goodbye!")
                break
            
            # Run the query
            run_agent_query(agent, user_input, thread_id)
            
        except KeyboardInterrupt:
            print("\n\nSession interrupted. Goodbye!")
            break
        except Exception as e:
            print(f"\nError: {str(e)}")
            print("Please try again with a different question.\n")


__all__ = [
    # Main functions
    "create_sql_agent",
    "run_agent_query",
    "run_interactive_session",
    # State
    "AgentState",
    # Configuration
    "model",
    "DB_URI",
    "DB_URL",
    "DB_LOCAL_PATH",
    "TOP_K_RESULTS",
    "THREAD_ID",
    # Tools
    "ALL_TOOLS",
    "get_database",
    # Graph
    "compile_agent_graph",
    "create_sql_agent_graph",
    "app",
]
