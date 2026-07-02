import sqlite3
import os

class ValidationError(Exception):
    """Raised when a database query or identifier validation fails."""
    pass

class SQLiteAdapter:
    def __init__(self, db_path=None):
        if db_path is None:
            self.db_path = os.path.join(os.path.dirname(__file__), "lab.db")
        else:
            self.db_path = db_path
        
        # Supported operators for safety validation
        self.SUPPORTED_OPERATORS = {
            "eq": "=",
            "ne": "!=",
            "gt": ">",
            "gte": ">=",
            "lt": "<",
            "lte": "<=",
            "like": "LIKE"
        }
        self.SUPPORTED_METRICS = {"count", "avg", "sum", "min", "max"}

    def connect(self):
        """Returns a sqlite3 connection with Row factory enabled."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        # Enable Foreign Keys support
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def list_tables(self):
        """Queries sqlite_master to return user-defined tables."""
        with self.connect() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
            return [row["name"] for row in cursor.fetchall()]

    def get_table_schema(self, table):
        """Returns column definitions for the specified table."""
        self.validate_table(table)
        with self.connect() as conn:
            cursor = conn.cursor()
            cursor.execute(f"PRAGMA table_info({table});")
            rows = cursor.fetchall()
            schema = {}
            for row in rows:
                schema[row["name"]] = {
                    "type": row["type"],
                    "notnull": bool(row["notnull"]),
                    "dflt_value": row["dflt_value"],
                    "pk": bool(row["pk"])
                }
            return schema

    def validate_table(self, table):
        """Ensures the table name is valid and exists in the database."""
        if not table or not isinstance(table, str):
            raise ValidationError("Table name must be a non-empty string.")
        
        # Simple sanity check for characters
        if not table.isalnum() and "_" not in table:
            raise ValidationError(f"Invalid characters in table name: {table}")

        tables = self.list_tables()
        if table not in tables:
            raise ValidationError(f"Table '{table}' does not exist. Available tables: {', '.join(tables)}")

    def validate_columns(self, table, columns):
        """Ensures that all specified columns exist in the table schema."""
        if not columns:
            return
        
        schema = self.get_table_schema(table)
        for col in columns:
            if col not in schema:
                raise ValidationError(f"Column '{col}' does not exist in table '{table}'.")

    def _parse_filters(self, table, filters):
        """
        Parses filter dictionary into WHERE SQL snippet and param list.
        Supports:
          - Simple key-value: {"cohort": "A1"}
          - Operator key-value: {"score": {"operator": "gt", "value": 90.0}}
          - List representation: {"score": [{"operator": "gt", "value": 70}, {"operator": "lt", "value": 90}]}
        """
        if not filters:
            return "", []

        if not isinstance(filters, dict):
            raise ValidationError("Filters must be a dictionary.")

        where_clauses = []
        params = []
        schema = self.get_table_schema(table)

        for col, condition in filters.items():
            if col not in schema:
                raise ValidationError(f"Filter column '{col}' does not exist in table '{table}'.")

            # Check if condition is a dictionary (operator structure)
            if isinstance(condition, dict) and "operator" in condition:
                op_name = condition.get("operator")
                val = condition.get("value")
                if op_name not in self.SUPPORTED_OPERATORS:
                    raise ValidationError(f"Unsupported operator '{op_name}'. Supported: {list(self.SUPPORTED_OPERATORS.keys())}")
                op_sql = self.SUPPORTED_OPERATORS[op_name]
                where_clauses.append(f"{col} {op_sql} ?")
                params.append(val)
            elif isinstance(condition, list):
                for cond in condition:
                    if not isinstance(cond, dict) or "operator" not in cond:
                        raise ValidationError("List filter elements must be dictionaries containing 'operator' and 'value'.")
                    op_name = cond.get("operator")
                    val = cond.get("value")
                    if op_name not in self.SUPPORTED_OPERATORS:
                        raise ValidationError(f"Unsupported operator '{op_name}'.")
                    op_sql = self.SUPPORTED_OPERATORS[op_name]
                    where_clauses.append(f"{col} {op_sql} ?")
                    params.append(val)
            else:
                # Default to equality
                where_clauses.append(f"{col} = ?")
                params.append(condition)

        where_sql = " WHERE " + " AND ".join(where_clauses) if where_clauses else ""
        return where_sql, params

    def search(self, table, columns=None, filters=None, limit=20, offset=0, order_by=None, descending=False):
        self.validate_table(table)
        
        schema = self.get_table_schema(table)
        if columns:
            self.validate_columns(table, columns)
            cols_str = ", ".join(columns)
        else:
            cols_str = "*"

        where_sql, params = self._parse_filters(table, filters)

        order_sql = ""
        if order_by:
            if order_by not in schema:
                raise ValidationError(f"Order by column '{order_by}' does not exist in table '{table}'.")
            direction = "DESC" if descending else "ASC"
            order_sql = f" ORDER BY {order_by} {direction}"

        # Safe limit/offset checks
        if not isinstance(limit, int) or limit < 0:
            raise ValidationError("Limit must be a non-negative integer.")
        if not isinstance(offset, int) or offset < 0:
            raise ValidationError("Offset must be a non-negative integer.")

        query = f"SELECT {cols_str} FROM {table}{where_sql}{order_sql} LIMIT ? OFFSET ?"
        params.extend([limit, offset])

        with self.connect() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    def insert(self, table, values):
        self.validate_table(table)
        
        if not values or not isinstance(values, dict):
            raise ValidationError("Insert values must be a non-empty dictionary.")

        schema = self.get_table_schema(table)
        cols = list(values.keys())
        self.validate_columns(table, cols)

        placeholders = ", ".join(["?" for _ in cols])
        cols_str = ", ".join(cols)
        query = f"INSERT INTO {table} ({cols_str}) VALUES ({placeholders})"
        params = [values[c] for c in cols]

        with self.connect() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            last_id = cursor.lastrowid
            
            # Fetch and return the inserted row
            # If the table has an integer primary key, we can query by lastrowid.
            # Otherwise we search using the values provided.
            pk_col = None
            for col_name, info in schema.items():
                if info["pk"]:
                    pk_col = col_name
                    break
            
            if pk_col and last_id:
                cursor.execute(f"SELECT * FROM {table} WHERE {pk_col} = ?", (last_id,))
                inserted_row = cursor.fetchone()
                if inserted_row:
                    return dict(inserted_row)
            
            # Fallback
            return values

    def aggregate(self, table, metric, column=None, filters=None, group_by=None):
        self.validate_table(table)

        if metric not in self.SUPPORTED_METRICS:
            raise ValidationError(f"Unsupported metric '{metric}'. Supported metrics: {list(self.SUPPORTED_METRICS)}")

        schema = self.get_table_schema(table)

        if column:
            if column != "*" and column not in schema:
                raise ValidationError(f"Column '{column}' does not exist in table '{table}'.")
        else:
            if metric != "count":
                raise ValidationError(f"Column is required for metric '{metric}'.")
            column = "*"

        group_by_sql = ""
        select_cols = []
        if group_by:
            if group_by not in schema:
                raise ValidationError(f"Group by column '{group_by}' does not exist in table '{table}'.")
            group_by_sql = f" GROUP BY {group_by}"
            select_cols.append(group_by)

        metric_sql = f"{metric.upper()}({column}) AS value"
        select_cols.append(metric_sql)
        select_str = ", ".join(select_cols)

        where_sql, params = self._parse_filters(table, filters)

        query = f"SELECT {select_str} FROM {table}{where_sql}{group_by_sql}"

        with self.connect() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
