# SQLite Database MCP Server with FastMCP

This repository contains a Model Context Protocol (MCP) server implemented in Python using FastMCP and backed by SQLite. It provides tools to search, insert, and aggregate database records, and exposes the database schemas as MCP resources.

## Project Structure

```text
implementation/
  db.py                # Database adapter (SQLiteAdapter) with validation logic
  init_db.py           # Database initialization and seed script
  lab.db               # SQLite database file (generated)
  mcp_server.py        # FastMCP server exposing tools and resources
  verify_server.py     # Direct adapter verification script
  start_inspector.bat  # Helper to start MCP Inspector on Windows
  tests/
    test_server.py     # Pytest unit tests for the MCP server
```

## Setup Instructions

### 1. Install Dependencies
Make sure you have python installed and the required libraries:
```bash
pip install mcp pytest
```

### 2. Initialize the Database
Run the initialization script to create the SQLite database (`lab.db`) with tables (`students`, `courses`, `enrollments`) and seed data:
```bash
python implementation/init_db.py
```

### 3. Run Automated Tests
You can run the unit tests to verify that the query validation, safety parameters, tools, and resources function correctly:
```bash
pytest implementation/tests/test_server.py
```

## Tool Descriptions

The MCP server exposes the following tools:

### 1. `search`
Search for records in a database table.
- **Parameters**:
  - `table` (string, required): Table name (e.g. `students`).
  - `filters` (object, optional): Query filters (e.g. `{"cohort": "A1"}` or `{"score": {"operator": "gt", "value": 90}}`).
  - `columns` (array of strings, optional): Columns to return.
  - `limit` (integer, optional, default: 20): Maximum rows to return.
  - `offset` (integer, optional, default: 0): Skip rows.
  - `order_by` (string, optional): Sort by column.
  - `descending` (boolean, optional, default: false): Sort descending.

### 2. `insert`
Insert a new record into a table.
- **Parameters**:
  - `table` (string, required): Table name.
  - `values` (object, required): Key-value pairs matching table columns.

### 3. `aggregate`
Compute aggregate metrics on a table.
- **Parameters**:
  - `table` (string, required): Table name.
  - `metric` (string, required): Aggregation metric (`count`, `avg`, `sum`, `min`, `max`).
  - `column` (string, optional): Column to aggregate.
  - `filters` (object, optional): Query filters.
  - `group_by` (string, optional): Group results by column.

## Resource Descriptions

Exposes schemas for LLM context:
- `schema://database`: Full database schema JSON.
- `schema://table/{table_name}`: Dynamic resource template for a single table schema.

## Testing with MCP Inspector

You can launch the Model Context Protocol Inspector to interactively test tools and resources:
- On Windows: Run `implementation/start_inspector.bat`
- Or run manually:
  ```bash
  npx -y @modelcontextprotocol/inspector python implementation/mcp_server.py
  ```

## Client Configurations

### Antigravity / Gemini CLI Configuration
Add the SQLite-lab server using:
```bash
gemini mcp add sqlite-lab python /ABSOLUTE/PATH/TO/implementation/mcp_server.py --description "SQLite lab FastMCP server" --timeout 10000
```
Or define inside your `.mcp.json` / `mcp_config.json`:
```json
{
  "mcpServers": {
    "sqlite-lab": {
      "command": "python",
      "args": ["/ABSOLUTE/PATH/TO/implementation/mcp_server.py"]
    }
  }
}
```
*(Replace `/ABSOLUTE/PATH/TO/` with the absolute path to your project folder).*