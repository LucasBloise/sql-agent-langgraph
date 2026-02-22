"""Custom tools for the LangGraph SQL agent.

This module defines custom tools using the @tool decorator for:
- Inspecting database schema
- Executing SQL queries safely
- Analyzing query results
"""

import re
from typing import Optional

from langchain_core.tools import tool
from langchain_community.utilities import SQLDatabase

from agent.configuration import DB_URI


# Database connection singleton
_db_instance: Optional[SQLDatabase] = None


def get_database() -> SQLDatabase:
    """Get or create the database connection singleton.
    
    Returns:
        SQLDatabase instance connected to the Chinook database
    """
    global _db_instance
    if _db_instance is None:
        _db_instance = SQLDatabase.from_uri(DB_URI)
    return _db_instance


@tool
def schema_inspector(table_names: Optional[str] = None) -> str:
    """Inspect the database schema to understand table structures.
    
    Use this tool to discover what tables exist in the database and their
    column definitions. Always call this before writing queries to understand
    the available data structure.
    
    Args:
        table_names: Optional comma-separated list of specific table names to inspect.
                    If not provided, returns information about all tables.
    
    Returns:
        A formatted string containing table names, column names, and data types.
    """
    db = get_database()
    
    # Get all usable table names
    all_tables = db.get_usable_table_names()
    
    if table_names:
        # Parse comma-separated table names
        requested_tables = [t.strip() for t in table_names.split(",")]
        # Filter to only valid tables
        tables_to_inspect = [t for t in requested_tables if t in all_tables]
        if not tables_to_inspect:
            return f"Error: None of the requested tables exist. Available tables: {', '.join(all_tables)}"
    else:
        tables_to_inspect = all_tables
    
    result_parts = []
    
    for table in tables_to_inspect:
        try:
            # Get table schema using SQL query
            schema_query = f"PRAGMA table_info({table});"
            columns_info = db.run(schema_query)
            result_parts.append(f"Table: {table}\nColumns: {columns_info}")
        except Exception as e:
            result_parts.append(f"Table: {table}\nError getting schema: {str(e)}")
    
    return "\n\n".join(result_parts)


@tool
def sql_executor(query: str, limit: int = 10) -> str:
    """Execute a SQL query against the database and return results.
    
    Use this tool to run SELECT queries after you understand the schema.
    Only SELECT queries are allowed - no INSERT, UPDATE, DELETE, or DROP operations.
    Results are limited to prevent overwhelming output.
    
    Args:
        query: The SQL SELECT query to execute. Must be a valid SQL query.
        limit: Maximum number of rows to return (default: 10).
    
    Returns:
        Query results as a formatted string, or an error message if the query fails.
    """
    db = get_database()
    
    # Security check: Only allow SELECT statements
    query_upper = query.strip().upper()
    forbidden_keywords = ["INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "CREATE", "TRUNCATE"]
    
    for keyword in forbidden_keywords:
        if keyword in query_upper:
            return f"Error: {keyword} statements are not allowed. Only SELECT queries are permitted."
    
    # Add LIMIT clause if not present and it's a SELECT query
    if "LIMIT" not in query_upper and query_upper.startswith("SELECT"):
        # Check if query ends with semicolon
        if query.strip().endswith(";"):
            query = query.rstrip(";")
        query = f"{query} LIMIT {limit}"
    
    try:
        result = db.run(query)
        return f"Query executed successfully.\nResults:\n{result}"
    except Exception as e:
        return f"Error executing query: {str(e)}\nPlease check your SQL syntax and try again."


@tool
def list_tables() -> str:
    """List all available tables in the database.
    
    Use this tool first to discover what tables are available for querying.
    This gives you an overview of the database structure before diving into
    specific table schemas.
    
    Returns:
        A formatted string listing all available table names.
    """
    db = get_database()
    tables = db.get_usable_table_names()
    
    if not tables:
        return "No tables found in the database."
    
    return f"Available tables in the database ({len(tables)} total):\n" + "\n".join(f"  - {table}" for table in tables)


# Export all tools for use in ToolNode
ALL_TOOLS = [schema_inspector, sql_executor, list_tables]
