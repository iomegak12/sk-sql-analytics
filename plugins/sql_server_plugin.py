"""
SQL Server Plugin for Semantic Kernel
Provides SQL Server query capabilities to the agent.
"""

from typing import Annotated
from semantic_kernel.functions import kernel_function
import pyodbc


class SQLServerPlugin:
    """Plugin that provides SQL Server query capabilities to the agent."""

    def __init__(self, connection_string: str):
        self.connection_string = connection_string

    @kernel_function(
        name="execute_query",
        description="Executes a SQL query against the database and returns results. Use this to retrieve data from the database."
    )
    def execute_query(
        self,
        query: Annotated[str, "The SQL SELECT query to execute"]
    ) -> Annotated[str, "Query results in a formatted string"]:
        """Execute a SQL query and return results."""
        try:
            # Display the SQL query being executed
            print(f"\n[SQL Query Generated]\n{query}\n")

            conn = pyodbc.connect(self.connection_string)
            cursor = conn.cursor()
            cursor.execute(query)

            # Get column names
            columns = [column[0] for column in cursor.description]

            # Fetch all rows
            rows = cursor.fetchall()

            # Format results
            results = []
            results.append(f"Executed Query:\n{query}\n")
            results.append("Results:")
            results.append(" | ".join(columns))
            results.append("-" * 80)

            for row in rows:
                results.append(" | ".join(str(value) for value in row))

            conn.close()

            return "\n".join(results) if results else f"Query: {query}\n\nNo results found."

        except Exception as e:
            return f"Query: {query}\n\nError executing query: {str(e)}"

    @kernel_function(
        name="get_schema",
        description="Gets the database schema information including tables and columns with their schema names. Use this to understand the database structure."
    )
    def get_schema(
        self,
        table_name: Annotated[str,
                              "The table name to get schema for, or 'all' for all tables"] = "all"
    ) -> Annotated[str, "Schema information with fully qualified table names"]:
        """Get database schema information."""
        try:
            conn = pyodbc.connect(self.connection_string)
            cursor = conn.cursor()

            if table_name.lower() == "all":
                # Get all tables with schema names
                cursor.execute("""
                    SELECT TABLE_SCHEMA, TABLE_NAME 
                    FROM INFORMATION_SCHEMA.TABLES 
                    WHERE TABLE_TYPE = 'BASE TABLE'
                    ORDER BY TABLE_SCHEMA, TABLE_NAME
                """)
                tables = cursor.fetchall()

                schema_info = [
                    "Database Tables (use fully qualified names with brackets like [SchemaName].[TableName]):\n"]

                for table in tables:
                    schema_name = table[0]
                    table_name_str = table[1]
                    full_table_name = f"[{schema_name}].[{table_name_str}]"
                    schema_info.append(f"\nTable: {full_table_name}")

                    # Get columns for each table
                    cursor.execute("""
                        SELECT COLUMN_NAME, DATA_TYPE, IS_NULLABLE
                        FROM INFORMATION_SCHEMA.COLUMNS
                        WHERE TABLE_SCHEMA = ? AND TABLE_NAME = ?
                    """, schema_name, table_name_str)
                    columns = cursor.fetchall()

                    for col in columns:
                        schema_info.append(
                            f"  - {col[0]} ({col[1]}) {'NULL' if col[2] == 'YES' else 'NOT NULL'}")
            else:
                # Parse schema and table name
                if '.' in table_name:
                    schema_name, table_name_only = table_name.split('.', 1)
                else:
                    # Try to find the table in any schema
                    cursor.execute("""
                        SELECT TABLE_SCHEMA
                        FROM INFORMATION_SCHEMA.TABLES
                        WHERE TABLE_NAME = ?
                    """, table_name)
                    result = cursor.fetchone()
                    if result:
                        schema_name = result[0]
                        table_name_only = table_name
                    else:
                        return f"Table '{table_name}' not found in any schema."

                # Get specific table schema
                cursor.execute("""
                    SELECT COLUMN_NAME, DATA_TYPE, IS_NULLABLE
                    FROM INFORMATION_SCHEMA.COLUMNS
                    WHERE TABLE_SCHEMA = ? AND TABLE_NAME = ?
                """, schema_name, table_name_only)
                columns = cursor.fetchall()

                schema_info = [f"Table: [{schema_name}].[{table_name_only}]\n"]
                for col in columns:
                    schema_info.append(
                        f"  - {col[0]} ({col[1]}) {'NULL' if col[2] == 'YES' else 'NOT NULL'}")

            conn.close()
            return "\n".join(schema_info)

        except Exception as e:
            return f"Error getting schema: {str(e)}"
