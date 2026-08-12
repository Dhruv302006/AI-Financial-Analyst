import os
import sqlite3
import re
from typing import Dict, Any, List

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "finance.db")

class DatabaseService:
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self.allowed_tables = {
            "users", "wallets", "transactions", 
            "transaction_metadata", "ledger_entries"
        }
        self.schema_str = self._introspect_schema()

    def get_database_schema(self) -> str:
        """Returns the pre-cached introspected schema of the database."""
        return self.schema_str

    def _introspect_schema(self) -> str:
        """Dynamically builds a textual representation of the SQLite database schema."""
        if not os.path.exists(self.db_path):
            return "Database file not found. Run setup_all.py."
            
        conn = None
        try:
            db_uri = f"file:{self.db_path}?mode=ro"
            conn = sqlite3.connect(db_uri, uri=True)
            cursor = conn.cursor()
            
            schema_lines = ["DATABASE SCHEMA:"]
            
            # Fetch all tables
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
            tables = [row[0] for row in cursor.fetchall()]
            
            for table in tables:
                if table not in self.allowed_tables:
                    continue
                schema_lines.append(f"\n- Table '{table}':")
                
                # Get columns: cid, name, type, notnull, dflt_value, pk
                cursor.execute(f"PRAGMA table_info({table})")
                cols = cursor.fetchall()
                
                # Get foreign keys: id, seq, table, from, to, on_update, on_delete, match
                cursor.execute(f"PRAGMA foreign_key_list({table})")
                fks = cursor.fetchall()
                fk_map = {fk[3]: (fk[2], fk[4]) for fk in fks} # mapping 'from_col' -> ('to_table', 'to_col')
                
                for col in cols:
                    col_name = col[1]
                    col_type = col[2]
                    is_pk = "PRIMARY KEY" if col[5] > 0 else ""
                    
                    fk_desc = ""
                    if col_name in fk_map:
                        to_table, to_col = fk_map[col_name]
                        fk_desc = f"FOREIGN KEY references {to_table}({to_col})"
                        
                    desc_parts = [col_type]
                    if is_pk:
                        desc_parts.append(is_pk)
                    if fk_desc:
                        desc_parts.append(fk_desc)
                        
                    schema_lines.append(f"  - {col_name} ({', '.join(desc_parts)})")
                    
            return "\n".join(schema_lines)
        except Exception as e:
            return f"Error introspecting database schema: {e}"
        finally:
            if conn:
                conn.close()

    def _make_authorizer(self):
        """Creates an authorizer callback that restricts access to allowed tables and blocks mutations."""
        def authorizer(action_code: int, arg1: str, arg2: str, db_name: str, trigger_name: str) -> int:
            # Action 20 is SQLITE_READ
            if action_code == 20:
                if arg1:
                    table_name = arg1.lower()
                    if table_name not in self.allowed_tables:
                        # Allow internal tables for schema loading, but block other user data tables
                        if not table_name.startswith("sqlite_"):
                            return 1 # SQLITE_DENY
            # Block mutation actions
            # Codes: 9 = DELETE, 11 = DROP TABLE, 12 = DROP VIEW, 18 = INSERT, 23 = UPDATE, 26 = ALTER TABLE, 27 = REINDEX, 29 = CREATE TRIGGER, 30 = DROP TRIGGER
            mutations = {9, 11, 12, 18, 23, 26, 27, 29, 30}
            if action_code in mutations:
                return 1 # SQLITE_DENY
            return 0 # SQLITE_OK
        return authorizer

    def _is_query_safe(self, sql_query: str) -> bool:
        # 1. Clean query: strip whitespace and convert to lowercase
        query_clean = sql_query.strip().lower()
        
        # Remove SQL comments (both -- and /* ... */)
        query_clean = re.sub(r'--.*$', '', query_clean, flags=re.MULTILINE)
        query_clean = re.sub(r'/\*.*?\*/', '', query_clean, flags=re.DOTALL)
        query_clean = query_clean.strip()
        
        if not query_clean:
            return False
            
        # 2. Must start with SELECT (ignoring leading whitespace/comments)
        if not query_clean.startswith("select"):
            return False
            
        # 3. Block mutation keywords in text representation
        forbidden_keywords = [
            "insert", "update", "delete", "drop", "alter", 
            "create", "replace", "attach", "pragma", "vacuum", 
            "reindex", "execute", "exec", "truncate"
        ]
        
        words = re.findall(r'\b[a-z_]+\b', query_clean)
        for keyword in forbidden_keywords:
            if keyword in words:
                return False
                
        return True

    def execute_query(self, sql_query: str, max_rows: int = 100) -> dict:
        """
        Executes a read-only SELECT query on the finance database.
        Returns a dict with success status, data rows, column names, or error messages.
        """
        # 1. Basic safety check
        if not self._is_query_safe(sql_query):
            return {
                "success": False,
                "error": "Security Restriction: Only SELECT queries on approved financial tables are permitted."
            }
            
        # 2. Syntax and schema verification via EXPLAIN
        db_uri = f"file:{self.db_path}?mode=ro"
        conn = None
        try:
            conn = sqlite3.connect(db_uri, uri=True)
            conn.set_authorizer(self._make_authorizer())
            cursor = conn.cursor()
            
            # Run explain to validate columns/tables/syntax without executing
            explain_query = f"EXPLAIN {sql_query.strip()}"
            cursor.execute(explain_query)
        except sqlite3.Error as e:
            return {
                "success": False,
                "error": f"Invalid SQL Query: {str(e)}. Please correct your query to match the database schema.",
                "schema": self.get_database_schema()
            }
        finally:
            if conn:
                conn.close()
                
        # 3. Apply limit
        query_clean = sql_query.strip()
        if not re.search(r'\blimit\s+\d+', query_clean.lower()):
            if query_clean.endswith(";"):
                query_clean = query_clean[:-1]
            query_clean = f"{query_clean} LIMIT {max_rows};"
            
        # 4. Execute query
        try:
            conn = sqlite3.connect(db_uri, uri=True)
            conn.set_authorizer(self._make_authorizer())
            cursor = conn.cursor()
            cursor.execute(query_clean)
            columns = [description[0] for description in cursor.description] if cursor.description else []
            rows = cursor.fetchall()
            data = [dict(zip(columns, row)) for row in rows]
            total_rows = len(data)
            return {
                "success": True,
                "query": query_clean,
                "columns": columns,
                "data": data[:15] if total_rows > 15 else data,
                "row_count": total_rows,
                "note": f"Truncated. Showing first 15 of {total_rows} total rows." if total_rows > 15 else None
            }
        except sqlite3.Error as e:
            return {
                "success": False,
                "query": query_clean,
                "error": f"Execution Error: {str(e)}"
            }
        finally:
            if conn:
                conn.close()

if __name__ == "__main__":
    db = DatabaseService()
    print("Introspected Schema:\n", db.get_database_schema())
    print("\nTesting safe query with FROM keyword in function:")
    res = db.execute_query("SELECT SUM(amount) FROM transactions WHERE strftime('%m', created_at) = '07'")
    print(res)
    
    print("\nTesting unauthorized table reading:")
    res = db.execute_query("SELECT * FROM sqlite_master")
    print(res)
