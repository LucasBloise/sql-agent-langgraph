"""Main entry point for the LangGraph SQL agent application.

This application demonstrates a SQL agent built with LangGraph featuring:
- Custom tools with @tool decorator
- ToolNode for unified tool execution
- Conditional routing based on user input
- MemorySaver for persistent checkpointing
- Comprehensive logging of transitions and outputs
"""

from database import setup_database
from agent import create_sql_agent, run_agent_query, run_interactive_session, THREAD_ID


def main():
    """Main function to run the LangGraph SQL agent."""
    print("=" * 60)
    print("LangGraph SQL Agent - Natural Language to SQL")
    print("=" * 60)
    
    print("\n[1/2] Setting up database...")
    db = setup_database()
    
    print("\n[2/2] Creating LangGraph SQL agent...")
    agent = create_sql_agent(db)
    
    # Example query
    question = "Which genre on average has the longest tracks?"
    print(f"\nRunning example query: {question}\n")
    #run_agent_query(agent, question, thread_id=THREAD_ID)
    
    # Uncomment below to run interactive session
    run_interactive_session(agent, thread_id=THREAD_ID)


if __name__ == "__main__":
    main()
