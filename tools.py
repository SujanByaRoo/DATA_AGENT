import sqlite3
import json

# This file contains all 5 tools that the AI agent can call
# Each function is a "tool" - the AI decides when to use them

DB_PATH = 'ecommerce.db'

def get_connection():
    """Helper function - creates database connection"""
    return sqlite3.connect(DB_PATH)

# ─────────────────────────────
# TOOL 1: GET SCHEMA
# ─────────────────────────────
def get_schema(table_name=None):
    """
    Tool 1: Retrieves database structure
    AI uses this to understand what tables and columns exist
    before writing any SQL query
    """
    conn = get_connection()
    cursor = conn.cursor()

    try:
        if table_name:
            # Get specific table structure
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()
            result = {
                "table": table_name,
                "columns": [
                    {
                        "name": col[1],
                        "type": col[2],
                        "not_null": bool(col[3]),
                        "primary_key": bool(col[5])
                    }
                    for col in columns
                ]
            }
        else:
            # Get all tables
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = cursor.fetchall()
            result = {"tables": {}}

            for table in tables:
                tname = table[0]
                cursor.execute(f"PRAGMA table_info({tname})")
                columns = cursor.fetchall()
                cursor.execute(f"SELECT COUNT(*) FROM {tname}")
                count = cursor.fetchone()[0]
                result["tables"][tname] = {
                    "columns": [
                        {"name": col[1], "type": col[2]}
                        for col in columns
                    ],
                    "row_count": count
                }

        conn.close()
        return {"success": True, "schema": result}

    except Exception as e:
        conn.close()
        return {"success": False, "error": str(e)}


# ─────────────────────────────
# TOOL 2: EXECUTE QUERY
# ─────────────────────────────
def execute_query(sql, description=""):
    """
    Tool 2: Runs a SQL query against the database
    AI generates the SQL, this function actually runs it
    Returns results as a list of dictionaries
    """
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(sql)
        rows = cursor.fetchall()

        # Get column names from cursor description
        columns = [description[0] for description in cursor.description]

        # Convert to list of dictionaries for easy reading
        result = []
        for row in rows:
            result.append(dict(zip(columns, row)))

        conn.close()
        return {
            "success": True,
            "sql": sql,
            "columns": columns,
            "rows": result,
            "count": len(result)
        }

    except Exception as e:
        conn.close()
        return {"success": False, "error": str(e), "sql": sql}


# ─────────────────────────────
# TOOL 3: GENERATE CHART
# ─────────────────────────────
def generate_chart(chart_type, title, labels, values, x_label="", y_label=""):
    """
    Tool 3: Creates chart configuration
    Frontend uses this config to render charts using Chart.js
    Supports: bar, line, pie, scatter
    """
    colors = [
        '#00e5ff', '#7c3aed', '#10b981', '#f59e0b',
        '#ef4444', '#3b82f6', '#ec4899', '#8b5cf6'
    ]

    # Build chart configuration for Chart.js
    chart_config = {
        "type": chart_type,
        "title": title,
        "labels": labels,
        "datasets": [{
            "label": title,
            "data": values,
            "backgroundColor": colors[:len(values)] if chart_type == "pie" else colors[0] + "cc",
            "borderColor": colors[0],
            "borderWidth": 2,
            "borderRadius": 4 if chart_type == "bar" else 0,
            "tension": 0.4
        }],
        "x_label": x_label,
        "y_label": y_label
    }

    return {
        "success": True,
        "chart_config": chart_config,
        "message": f"{chart_type.capitalize()} chart '{title}' generated successfully"
    }


# ─────────────────────────────
# TOOL 4: GENERATE FLOWCHART
# ─────────────────────────────
def generate_flowchart(diagram_type, title, elements, connections):
    """
    Tool 4: Creates flowchart/diagram configuration
    Supports: er_diagram, process_flow
    Frontend renders this as SVG
    """
    return {
        "success": True,
        "diagram_config": {
            "type": diagram_type,
            "title": title,
            "elements": elements,
            "connections": connections
        },
        "message": f"{diagram_type} '{title}' generated successfully"
    }


# ─────────────────────────────
# TOOL 5: EXPLAIN DATA
# ─────────────────────────────
def explain_data(data_summary, context=""):
    """
    Tool 5: Returns structured explanation request
    AI will generate natural language insights based on data
    """
    return {
        "success": True,
        "data_summary": data_summary,
        "context": context,
        "message": "Data explanation generated"
    }


# ─────────────────────────────
# TOOL DEFINITIONS FOR AI
# ─────────────────────────────
# This tells the AI what tools exist and how to use them
# The AI reads these descriptions to decide which tool to call
TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "get_schema",
            "description": "Retrieve database schema - tables, columns, types, row counts. Use this first before writing any SQL query.",
            "parameters": {
                "type": "object",
                "properties": {
                    "table_name": {
                        "type": "string",
                        "description": "Optional specific table name. Leave empty to get all tables."
                    }
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "execute_query",
            "description": "Execute a SQL SELECT query against the ecommerce database and return results.",
            "parameters": {
                "type": "object",
                "properties": {
                    "sql": {
                        "type": "string",
                        "description": "Valid SQLite SELECT query to execute"
                    },
                    "description": {
                        "type": "string",
                        "description": "Human readable description of what this query does"
                    }
                },
                "required": ["sql"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "generate_chart",
            "description": "Generate a data visualization chart. Use after execute_query to visualize results.",
            "parameters": {
                "type": "object",
                "properties": {
                    "chart_type": {
                        "type": "string",
                        "enum": ["bar", "line", "pie", "scatter"],
                        "description": "Type of chart to generate"
                    },
                    "title": {
                        "type": "string",
                        "description": "Chart title"
                    },
                    "labels": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Labels for each data point"
                    },
                    "values": {
                        "type": "array",
                        "items": {"type": "number"},
                        "description": "Numeric values for each label"
                    },
                    "x_label": {"type": "string", "description": "X axis label"},
                    "y_label": {"type": "string", "description": "Y axis label"}
                },
                "required": ["chart_type", "title", "labels", "values"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "generate_flowchart",
            "description": "Generate ER diagrams or process flow diagrams.",
            "parameters": {
                "type": "object",
                "properties": {
                    "diagram_type": {
                        "type": "string",
                        "enum": ["er_diagram", "process_flow"],
                        "description": "Type of diagram"
                    },
                    "title": {"type": "string", "description": "Diagram title"},
                    "elements": {
                        "type": "array",
                        "description": "List of nodes with id, label, type, fields"
                    },
                    "connections": {
                        "type": "array",
                        "description": "List of connections with from, to, label"
                    }
                },
                "required": ["diagram_type", "title", "elements", "connections"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "explain_data",
            "description": "Generate business insights and explanations from data results.",
            "parameters": {
                "type": "object",
                "properties": {
                    "data_summary": {
                        "type": "string",
                        "description": "Summary of the data to explain"
                    },
                    "context": {
                        "type": "string",
                        "description": "Business context for better explanation"
                    }
                },
                "required": ["data_summary"]
            }
        }
    }
]


def execute_tool(tool_name, tool_args):
    """
    This function receives tool calls from the AI
    and routes them to the correct Python function
    """
    # Fix: if tool_args is None, use empty dict
    if tool_args is None:
        tool_args = {}
        
    if tool_name == "get_schema":
        return get_schema(**tool_args)
    elif tool_name == "execute_query":
        return execute_query(**tool_args)
    elif tool_name == "generate_chart":
        return generate_chart(**tool_args)
    elif tool_name == "generate_flowchart":
        return generate_flowchart(**tool_args)
    elif tool_name == "explain_data":
        return explain_data(**tool_args)
    else:
        return {"success": False, "error": f"Unknown tool: {tool_name}"}