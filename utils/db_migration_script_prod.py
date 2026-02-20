#!/usr/bin/env python3
"""
TAQA Admin Tables - Production Migration Script (Step 1)
========================================================
Run this script against PRODUCTION database to:
1. Get max(ID) for each admin table
2. Generate INSERT...SELECT statements for rows where ID > max_prod_id

Output files:
- db_migration_max_ids_prod.sql  : SELECT max(ID) statements (for reference)
- db_migration_insert_select_prod.sql : INSERT...SELECT statements (input for dev script)
- db_migration_max_ids_prod.json  : Max IDs for dev script

Usage:
    python utils/db_migration_script_prod.py

Ensure PROD database connection in config/.env before running.
"""
import os
import sys
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pyodbc
from config import SQL_DB_USERNAME, SQL_DB_PASSWORD, SQL_DB_HOST, SQL_DB_PORT, SQL_DB_NAME, DRIVER_NAME

# Admin tables to migrate (from models/admin)
ADMIN_TABLES = [
    "IX_APP_CONFIGURATION",
    "IX_BUSINESS_MESSAGE",
    "IX_BUS_MESSAGE_VALUES",
    "IX_DROPDOWN_MASTER",
    "IX_DROPDOWN_DETAILS",
    "IX_DROPDOWN_VALUES",
    "IX_FEATURE",
    "IX_INTERFACE_MASTER",
    "IX_MENU",
    "IX_MESSAGE_LABEL_VALUES",
    "IX_MODULE",
    "IX_ROLE_PERMISSION",
    "IX_OPERATION",
    "IX_UILABEL"
    "IX_UILABEL_VALUE",
    # "IX_DROPDOWN_MAPPING",  # Composite PK, excluded per user
    # "IX_PERMISSION",  # this needs to run manually as primary key is not int typee

]


def get_connection(server: str = None, database: str = None) -> pyodbc.Connection:
    """Create pyodbc connection to SQL Server."""
    server = server or SQL_DB_HOST
    database = database or SQL_DB_NAME 
    conn_str = (
        f"DRIVER={{{DRIVER_NAME}}};"
        f"SERVER={server};"
        f"DATABASE={database};"
        f"UID={SQL_DB_USERNAME};"
        f"PWD={SQL_DB_PASSWORD};"
        f"TrustServerCertificate=yes;"
    )
    return pyodbc.connect(conn_str)


def get_table_columns(conn: pyodbc.Connection, table_name: str) -> list:
    """Get column names for a table from INFORMATION_SCHEMA."""
    cursor = conn.cursor()
    cursor.execute(
        "SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME = ? ORDER BY ORDINAL_POSITION",
        (table_name,),
    )
    return [row[0] for row in cursor.fetchall()]


def table_exists(conn: pyodbc.Connection, table_name: str) -> bool:
    """Check if table exists."""
    cursor = conn.cursor()
    cursor.execute(
        "SELECT COUNT(*) FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_NAME = ?",
        (table_name,),
    )
    return cursor.fetchone()[0] > 0


def get_max_id(conn: pyodbc.Connection, table_name: str) -> int | None:
    """Get max(ID) for table. Returns None if table has no ID column or is empty."""
    cursor = conn.cursor()
    try:
        cursor.execute(f"SELECT MAX(ID) FROM [{table_name}]")
        row = cursor.fetchone()
        return row[0] if row and row[0] is not None else 0
    except pyodbc.Error:
        return None

def write_to_file(file_path, data):
    try :
        if not file_path:
            file_path = os.path.join(os.path.dirname(__file__), "db_migration_insert_select_prod_update.sql")
        if not isinstance(data, str):
            data = str(data)
        clean_data = data.replace("\\n", "\n")  # Replace escaped newlines
        clean_data = clean_data.replace("\\r\\n", "\n")  # Handle any Windows-style escapes if needed
        
        with open(file_path, "w", encoding='utf-8', newline='\n') as f:  # Explicitly set newline to \n
            f.write(clean_data)
        return {"result": True, "message": "File written successfully"}
    except Exception as e:
        return {"result": False, "error": "Error writing to file: " + str(e)}

# import pyodbc


def execute_sql_script(sql_string):
    conn = None
    cursor = None
    errors = []
    successes = []
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql_string = sql_string.replace("\\n", "\n")  # Replace escaped newlines
        sql_string = sql_string.replace("\\r", "\r")  # Handle any escaped carriage returns if needed
        sql_string = sql_string.replace("\\\\", "\\")  # Unescape any literal backslashes
        
        # Improved cleaning: Only add lines that have content beyond comments
        cleaned_lines = []
        for line in sql_string.split('\n'):  # Split on actual newlines
            stripped_line = line.strip()
            if stripped_line and not (stripped_line.startswith('--') or stripped_line.startswith('/*')):
                cleaned_lines.append(stripped_line)  # Add only if it's not empty and not a comment
            elif stripped_line and ';' in stripped_line:  # Keep lines with SQL-like content (e.g., containing ';')
                cleaned_lines.append(stripped_line)  # This is a heuristic to catch potential SQL
            
        full_sql = '\n'.join(cleaned_lines).strip()  # Rejoin
        print(f"Cleaned SQL: {full_sql}")  # Debugging: See what's left after cleaning
        
        if not full_sql:
            return {"result": False, "message": "No valid SQL content after cleaning"}
        
        statements = [s.strip() for s in full_sql.split(';') if s.strip()]  # Split by ';' and filter
        print(f"Statements detected: {len(statements)} - {statements}")  # Debugging
        
        for idx, statement in enumerate(statements, start=1):
            full_statement = statement + ';'  # Ensure each statement ends with ';'
            try:
                if full_statement.strip():
                    cursor.execute(full_statement)
                    successes.append(idx)
            except Exception as e:
                errors.append({"statement": idx, "error": str(e), "failed_statement": statement})
        
        if errors:
            conn.rollback()
            return {"result": False, "message": f"{len(errors)} statements failed", "errors": errors, "successes": successes}
        conn.commit()
        return {"result": True, "message": "All statements executed successfully", "successes": successes}
    
    except Exception as e:
        return {"result": False, "error": f"General error: {str(e)}"}
    
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

def main():
    print("Connecting to PRODUCTION database...")
    conn = get_connection()

    output_dir = os.path.dirname(__file__)
    # max_ids_sql = os.path.join(output_dir, "db_migration_max_ids_prod.sql")
    # insert_select_sql = os.path.join(output_dir, "db_migration_insert_select_prod.sql")
    max_ids_json = os.path.join(output_dir, "db_migration_max_ids_prod.json")

    max_ids_lines = [
        "-- Run this script on PRODUCTION to get max IDs",
        "-- Capture output and use for migration",
        "",
    ]
    insert_select_lines = [
        "-- INSERT...SELECT statements (run on DEV to extract data)",
        "-- Generated from PROD max IDs",
        "-- This script is used as INPUT for db_migration_script_dev.py",
        "",
    ]

    max_id_values = {}

    for table in ADMIN_TABLES:
        if not table_exists(conn, table):
            max_ids_lines.append(f"-- Table {table} does not exist, skipping")
            max_ids_lines.append("")
            continue

        max_ids_lines.append(f"SELECT MAX(ID) AS MAX_ID, '{table}' AS TABLE_NAME FROM [{table}];")
        max_ids_lines.append("")

        max_id = get_max_id(conn, table)
        if max_id is None:
            max_ids_lines.append(f"-- Could not get max ID for {table}")
            max_ids_lines.append("")
            continue

        max_id_values[table] = max_id

        columns = get_table_columns(conn, table)
        if "ID" not in columns:
            insert_select_lines.append(f"-- {table}: No ID column, skipping")
            insert_select_lines.append("")
            continue

        cols_bracketed = ", ".join(f"[{c}]" for c in columns)
        insert_select_lines.append(f"-- {table} (max_id on prod: {max_id})")
        insert_select_lines.append(
            f"INSERT INTO [{table}] ({cols_bracketed}) "
            f"SELECT {cols_bracketed} FROM [{table}] WHERE ID > {max_id};"
        )
        insert_select_lines.append("")

    conn.close()


    # Write max_id_values to JSON for dev script
    with open(max_ids_json, "w") as f:
        json.dump(max_id_values, f, indent=2)
    print(f"Written: {max_ids_json}")
    print("\nDone. Run db_migration_script_dev.py against DEV to generate INSERT...VALUES.")
    return max_id_values

if __name__ == "__main__":
    main()
