"""
MCP SERVER — "University assistant"
-----------------------------------
The server exposes 3 kinds of primitives:
  1) Tool     — a function the model calls (performs an action)
  2) Resource — data to read (file, table, config)
  3) Prompt   — a ready-made template (the user picks it)

Run:  python server.py      (stdio transport)
"""
from mcp.server.mcpserver import MCPServer

mcp = MCPServer("university-server")

# --- "Database" (a plain dict for the demo) ----------------------------------
STUDENTS = {
    "S001": {"name": "Aziza Karimova", "group": "AI-21", "grade": 92},
    "S002": {"name": "Bekzod Tursunov", "group": "AI-21", "grade": 78},
    "S003": {"name": "Dilnoza Rahimova", "group": "DS-22", "grade": 85},
}
WEATHER = {"tashkent": "+4°C, cloudy", "samarkand": "+2°C, sunny", "bukhara": "+6°C, clear"}


# 1) TOOLS — model-controlled -------------------------------------------------
@mcp.tool()
def get_student(student_id: str) -> str:
    """Returns the student's name, group and grade by student ID."""
    s = STUDENTS.get(student_id.upper())
    if s is None:
        return f"No student with ID {student_id}"
    return f"{s['name']} | group: {s['group']} | grade: {s['grade']}"


@mcp.tool()
def get_weather(city: str) -> str:
    """Returns the current weather for a city."""
    return WEATHER.get(city.lower(), f"No data for {city}")


@mcp.tool()
def average_grade(group: str) -> float:
    """Calculates the average grade of a group."""
    grades = [s["grade"] for s in STUDENTS.values() if s["group"] == group.upper()]
    return round(sum(grades) / len(grades), 1) if grades else 0.0


# 2) RESOURCES — application-controlled ---------------------------------------
@mcp.resource("uni://syllabus")
def syllabus() -> str:
    """Course syllabus (static resource)."""
    return "Week 1: LLM basics\nWeek 2: MCP\nWeek 3: RAG\nWeek 4: Agents"


@mcp.resource("uni://students/{student_id}")
def student_card(student_id: str) -> dict:
    """Student card (resource template — the URI has a parameter)."""
    return STUDENTS.get(student_id.upper(), {})


# 3) PROMPTS — user-controlled ------------------------------------------------
@mcp.prompt()
def explain_topic(topic: str, level: str = "beginner") -> str:
    """A ready-made prompt template for explaining a topic."""
    return f"Explain '{topic}' to a {level}-level student with simple examples."


if __name__ == "__main__":
    mcp.run()  # default: stdio transport
