# --- Tool Definitions & Implementations ---
"""
Defines the tools available to the AI agent.
Each tool has: a JSON schema (for Ollama) and a Python function (to execute).
"""
import json
from datetime import datetime


# ============================================================
#  Tool Implementations
# ============================================================

def get_current_time(**kwargs):
    """Return the current date and time."""
    now = datetime.now()
    return json.dumps({
        "time": now.strftime("%H:%M:%S"),
        "date": now.strftime("%Y-%m-%d"),
        "day": now.strftime("%A"),
    })


def calculate(expression: str = "", **kwargs):
    """Safely evaluate a math expression."""
    allowed = set("0123456789+-*/.() ")
    if not expression or not all(c in allowed for c in expression):
        return json.dumps({"error": "Invalid expression. Use numbers and +-*/ only."})
    try:
        result = eval(expression)  # safe: only numbers & operators allowed
        return json.dumps({"expression": expression, "result": result})
    except Exception as e:
        return json.dumps({"error": str(e)})


def get_weather(city: str = "Unknown", **kwargs):
    """Return simulated weather for a city (no real API needed)."""
    # Fake but deterministic weather based on city name length
    import hashlib
    h = int(hashlib.md5(city.lower().encode()).hexdigest()[:4], 16)
    temp = 15 + (h % 25)          # 15-39 °C
    humidity = 30 + (h % 50)      # 30-79 %
    conditions = ["Sunny", "Cloudy", "Partly Cloudy", "Rainy", "Windy", "Foggy"]
    condition = conditions[h % len(conditions)]
    return json.dumps({
        "city": city,
        "temperature_c": temp,
        "humidity_percent": humidity,
        "condition": condition,
        "note": "This is simulated data for demo purposes.",
    })


# ============================================================
#  Tool Registry  (name → function)
# ============================================================

TOOL_FUNCTIONS = {
    "get_current_time": get_current_time,
    "calculate": calculate,
    "get_weather": get_weather,
}


# ============================================================
#  Ollama Tool Definitions  (JSON schema format)
# ============================================================

TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Get the current date, time, and day of the week.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "Evaluate a mathematical expression. Use this for any math calculation.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "The math expression to evaluate, e.g. '2 + 3 * 4'",
                    },
                },
                "required": ["expression"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get the current weather for a given city.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "The city name, e.g. 'Tokyo'",
                    },
                },
                "required": ["city"],
            },
        },
    },
]


def execute_tool(name: str, arguments: dict) -> str:
    """Look up a tool by name and execute it with the given arguments."""
    func = TOOL_FUNCTIONS.get(name)
    if not func:
        return json.dumps({"error": f"Unknown tool: {name}"})
    return func(**arguments)
