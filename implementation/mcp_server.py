import json
import os
import sys

# Ensure correct path so we can import from implementation
sys.path.append(os.path.dirname(__file__))

try:
    from fastmcp import FastMCP
except ImportError:
    from mcp.server.fastmcp import FastMCP

from db import SQLiteAdapter

# Create the FastMCP server
mcp = FastMCP("SQLite Lab MCP Server")

# Instantiate the SQLite Adapter
adapter = SQLiteAdapter()

@mcp.tool(name="search")
def search(
    table: str,
    filters: dict = None,
    columns: list = None,
    limit: int = 20,
    offset: int = 0,
    order_by: str = None,
    descending: bool = False
) -> list:
    """
    Search for records in a database table.

    Args:
        table: The table to search (e.g. "students").
        filters: Optional filters dict, e.g. {"cohort": "A1"} or {"score": {"operator": "gt", "value": 90.0}}.
        columns: List of columns to retrieve. Defaults to all columns.
        limit: Maximum number of rows to return.
        offset: Number of rows to skip.
        order_by: Name of the column to sort by.
        descending: Whether to sort descending (True) or ascending (False).
    """
    return adapter.search(table, columns, filters, limit, offset, order_by, descending)

@mcp.tool(name="insert")
def insert(table: str, values: dict) -> dict:
    """
    Insert a new record into a table.

    Args:
        table: The table to insert into.
        values: Dictionary of column-value pairs (e.g. {"name": "Jane", "cohort": "A1", "email": "jane@example.com"}).
    """
    return adapter.insert(table, values)

@mcp.tool(name="aggregate")
def aggregate(
    table: str,
    metric: str,
    column: str = None,
    filters: dict = None,
    group_by: str = None
) -> list:
    """
    Compute aggregate metrics on a table (e.g. COUNT, AVG, SUM, MIN, MAX).

    Args:
        table: The table to aggregate.
        metric: The aggregation function (one of: count, avg, sum, min, max).
        column: The column to aggregate (required for all except count).
        filters: Optional filters to apply.
        group_by: Optional column to group results by.
    """
    return adapter.aggregate(table, metric, column, filters, group_by)

@mcp.resource("schema://database")
def database_schema() -> str:
    """
    Exposes the full database schema containing all tables and column definitions.
    """
    tables = adapter.list_tables()
    full_schema = {}
    for table in tables:
        full_schema[table] = adapter.get_table_schema(table)
    return json.dumps(full_schema, indent=2)

@mcp.resource("schema://table/{table_name}")
def table_schema(table_name: str) -> str:
    """
    Exposes the schema for a single database table.
    """
    schema = adapter.get_table_schema(table_name)
    return json.dumps(schema, indent=2)

if __name__ == "__main__":
    mcp.run()
