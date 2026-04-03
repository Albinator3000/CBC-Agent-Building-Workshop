"""
GOOGLE ADK AGENT BUILDING WALKTHROUGH
======================================

This comprehensive guide walks you through building agents using Google's Agent Development Kit (ADK).

TABLE OF CONTENTS:
1. Core Concepts
2. Setting Up Your Environment
3. Building Your First Agent (Basic)
4. Adding Tools to Your Agent
5. Working with Multiple Agents
6. Advanced Patterns
7. Best Practices
8. Common Pitfalls
9. Practice Exercises

"""

# ==============================================================================
# 1. CORE CONCEPTS
# ==============================================================================

"""
WHAT IS AN AGENT?
-----------------
An agent is an AI-powered system that can:
- Understand natural language
- Use tools/functions to perform actions
- Make decisions based on context
- Maintain conversation state

GOOGLE ADK AGENT ANATOMY:
-------------------------
Agent(
    model="gemini-1.5-pro",        # The LLM powering the agent
    name="agent_name",              # Identifier for the agent
    description="...",              # What the agent does
    instruction="...",              # System prompt/behavior guide
    tools=[func1, func2]            # Functions the agent can call
)

KEY COMPONENTS:
---------------
1. MODEL: The brain (LLM) that understands and generates responses
2. NAME: Identifies the agent (useful with multiple agents)
3. DESCRIPTION: Brief summary of agent's purpose
4. INSTRUCTION: Detailed prompt guiding agent behavior
5. TOOLS: Python functions the agent can execute
"""

# ==============================================================================
# 2. SETTING UP YOUR ENVIRONMENT
# ==============================================================================

"""
STEP 1: Install Google ADK
---------------------------
pip install google-genai-adk

STEP 2: Set up API credentials
-------------------------------
1. Get API key from Google AI Studio (aistudio.google.com)
2. Create .env file:
   GOOGLE_API_KEY=your_api_key_here
   MODEL_ONE=gemini-1.5-pro
   MODEL_TWO=gemini-1.5-flash
   MODEL_THREE=gemini-2.0-flash-exp

STEP 3: Install dependencies
-----------------------------
pip install python-dotenv
"""

# ==============================================================================
# 3. BUILDING YOUR FIRST AGENT (BASIC)
# ==============================================================================

# EXAMPLE 1: Minimal Agent (No Tools)
# ------------------------------------
import os
from dotenv import load_dotenv
from google.adk.agents.llm_agent import Agent

load_dotenv()

# Basic agent with no tools - just conversation
basic_agent = Agent(
    model=os.getenv('MODEL_ONE'),
    name='basic_assistant',
    description="A simple conversational assistant",
    instruction="You are a helpful assistant. Answer questions clearly and concisely."
)

# Using the agent:
# response = basic_agent.run("What is Python?")
# print(response)

# ==============================================================================
# 4. ADDING TOOLS TO YOUR AGENT
# ==============================================================================

"""
TOOLS = Python functions your agent can call
--------------------------------------------

CRITICAL RULES FOR TOOLS:
1. Must have TYPE HINTS for all parameters
2. Must have a DOCSTRING explaining what it does
3. Should return structured data (dict, list, etc.)
4. Keep them simple and focused (single responsibility)
"""

# EXAMPLE 2: Agent with Simple Tools
# -----------------------------------
import datetime as dt

# Tool storage
tasks = {}

# TOOL 1: Create a task
def create_task(title: str, priority: str = "medium") -> dict:
    """
    Creates a new task with a title and priority.

    Args:
        title: The task description
        priority: Priority level (low, medium, high)

    Returns:
        dict: The created task information
    """
    task_id = len(tasks) + 1
    task = {
        'id': task_id,
        'title': title,
        'priority': priority,
        'created_at': dt.datetime.now().isoformat(),
        'status': 'pending'
    }
    tasks[task_id] = task
    return {
        "status": "success",
        "message": f"Task created with ID {task_id}",
        "task": task
    }

# TOOL 2: List all tasks
def list_tasks(filter_by: str = "all") -> dict:
    """
    Lists tasks, optionally filtered by status.

    Args:
        filter_by: Filter tasks by status (all, pending, completed)

    Returns:
        dict: List of tasks matching the filter
    """
    if filter_by == "all":
        filtered = list(tasks.values())
    else:
        filtered = [t for t in tasks.values() if t['status'] == filter_by]

    return {
        "status": "success",
        "count": len(filtered),
        "tasks": filtered
    }

# TOOL 3: Update task status
def update_task_status(task_id: int, new_status: str) -> dict:
    """
    Updates the status of a task.

    Args:
        task_id: The ID of the task to update
        new_status: New status (pending, in_progress, completed)

    Returns:
        dict: Updated task information
    """
    if task_id not in tasks:
        return {
            "status": "error",
            "message": f"Task {task_id} not found"
        }

    tasks[task_id]['status'] = new_status
    return {
        "status": "success",
        "message": f"Task {task_id} updated to {new_status}",
        "task": tasks[task_id]
    }

# Create agent with tools
task_agent = Agent(
    model=os.getenv('MODEL_ONE'),
    name='task_manager',
    description="Helps manage tasks and to-do lists",
    instruction="""You are a task management assistant.

AVAILABLE TOOLS:
- create_task(title, priority): Creates a new task
- list_tasks(filter_by): Lists tasks (filter: all, pending, completed)
- update_task_status(task_id, new_status): Updates task status

BEHAVIOR GUIDELINES:
1. Extract task details from natural language
2. Use appropriate tools based on user intent
3. Confirm actions with clear responses
4. Suggest priorities for tasks when user doesn't specify

EXAMPLES:

User: "Add buy groceries to my list"
→ Call create_task("buy groceries", "medium")
→ Respond: "I've added 'buy groceries' as a medium priority task."

User: "Show me all my tasks"
→ Call list_tasks("all")
→ Respond: Present the tasks in a clear format

User: "Mark task 1 as done"
→ Call update_task_status(1, "completed")
→ Respond: "Task 1 has been marked as completed!"

Be proactive and helpful!""",
    tools=[create_task, list_tasks, update_task_status]
)

# ==============================================================================
# 5. WORKING WITH MULTIPLE AGENTS
# ==============================================================================

"""
MULTI-AGENT PATTERNS
--------------------
1. SPECIALIST AGENTS: Each handles a specific domain
2. COORDINATOR AGENT: Routes requests to specialists
3. HIERARCHICAL: Manager agent delegates to worker agents
"""

# EXAMPLE 3: Multi-Agent System
# ------------------------------

# Specialist 1: Weather Agent
def get_weather(location: str) -> dict:
    """Gets weather information for a location (mock)."""
    return {
        "location": location,
        "temperature": 72,
        "condition": "Sunny",
        "humidity": 45
    }

weather_agent = Agent(
    model=os.getenv('MODEL_TWO'),
    name='weather_specialist',
    description="Provides weather information",
    instruction="You provide weather information. Use get_weather tool and present results clearly.",
    tools=[get_weather]
)

# Specialist 2: Calculator Agent
def calculate(expression: str) -> dict:
    """Evaluates a mathematical expression safely."""
    try:
        # Safe evaluation (limited to math operations)
        result = eval(expression, {"__builtins__": {}}, {})
        return {"status": "success", "result": result, "expression": expression}
    except Exception as e:
        return {"status": "error", "message": str(e)}

calculator_agent = Agent(
    model=os.getenv('MODEL_TWO'),
    name='calculator',
    description="Performs mathematical calculations",
    instruction="You are a calculator. Use the calculate tool for math operations.",
    tools=[calculate]
)

# Coordinator Agent (routes to specialists)
# Note: This requires more advanced ADK features like agent calling
# For now, you'd manually route in your application logic

# ==============================================================================
# 6. ADVANCED PATTERNS
# ==============================================================================

"""
PATTERN 1: STATE MANAGEMENT
---------------------------
Maintain state across tool calls
"""

class RunTracker:
    """Example: Stateful tool wrapper"""
    def __init__(self):
        self.runs = {}
        self.counter = 0

    def add_run(self, distance: float, duration_minutes: int) -> dict:
        """Adds a run to the tracker."""
        self.counter += 1
        run = {
            'id': self.counter,
            'distance': distance,
            'duration': duration_minutes,
            'pace': duration_minutes / distance,  # min/mile
            'timestamp': dt.datetime.now().isoformat()
        }
        self.runs[self.counter] = run
        return {"status": "success", "run": run}

    def get_statistics(self) -> dict:
        """Gets running statistics."""
        if not self.runs:
            return {"status": "success", "message": "No runs recorded yet"}

        total_distance = sum(r['distance'] for r in self.runs.values())
        avg_pace = sum(r['pace'] for r in self.runs.values()) / len(self.runs)

        return {
            "status": "success",
            "total_runs": len(self.runs),
            "total_distance": total_distance,
            "average_pace": avg_pace
        }

# Usage with agent:
tracker = RunTracker()

running_agent = Agent(
    model=os.getenv('MODEL_ONE'),
    name='running_coach',
    description="Tracks running activities and provides insights",
    instruction="Help users track their runs and provide statistics.",
    tools=[tracker.add_run, tracker.get_statistics]
)

"""
PATTERN 2: TOOL CHAINING
------------------------
One tool's output feeds into another
"""

# Example: Research and summarize pattern
def search_articles(topic: str) -> dict:
    """Searches for articles on a topic (mock)."""
    return {
        "topic": topic,
        "articles": [
            {"title": "Article 1", "url": "http://example.com/1"},
            {"title": "Article 2", "url": "http://example.com/2"}
        ]
    }

def summarize_content(url: str) -> dict:
    """Summarizes content from a URL (mock)."""
    return {
        "url": url,
        "summary": f"Summary of content from {url}"
    }

research_agent = Agent(
    model=os.getenv('MODEL_ONE'),
    name='researcher',
    description="Researches topics and provides summaries",
    instruction="""Research topics by:
1. First calling search_articles to find relevant articles
2. Then calling summarize_content for each article
3. Present a comprehensive summary""",
    tools=[search_articles, summarize_content]
)

"""
PATTERN 3: VALIDATION AND ERROR HANDLING
-----------------------------------------
Tools should validate inputs and handle errors gracefully
"""

def book_appointment(date: str, time: str, service: str) -> dict:
    """Books an appointment with validation."""
    # Validate date format
    try:
        appointment_date = dt.datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        return {
            "status": "error",
            "message": "Invalid date format. Use YYYY-MM-DD"
        }

    # Check if date is in future
    if appointment_date < dt.datetime.now():
        return {
            "status": "error",
            "message": "Cannot book appointments in the past"
        }

    # Validate service type
    valid_services = ["haircut", "massage", "consultation"]
    if service not in valid_services:
        return {
            "status": "error",
            "message": f"Invalid service. Choose from: {', '.join(valid_services)}"
        }

    # Book appointment
    return {
        "status": "success",
        "message": f"Appointment booked for {date} at {time}",
        "details": {
            "date": date,
            "time": time,
            "service": service
        }
    }

# ==============================================================================
# 7. BEST PRACTICES
# ==============================================================================

"""
✅ DO'S:
--------
1. CLEAR INSTRUCTIONS: Write detailed agent instructions with examples
2. TYPE HINTS: Always use type hints in tool functions
3. DOCSTRINGS: Document what each tool does
4. RETURN STRUCTURED DATA: Tools should return dicts/lists, not plain strings
5. ERROR HANDLING: Validate inputs and return helpful error messages
6. SPECIFIC NAMES: Use descriptive names for agents and tools
7. SINGLE RESPONSIBILITY: Each tool should do ONE thing well
8. TEST TOOLS INDEPENDENTLY: Test tool functions before adding to agent
9. MOCK EXTERNAL APIS: Start with mock data, add real APIs later
10. INCREMENTAL BUILDING: Start simple, add complexity gradually

❌ DON'TS:
----------
1. NO TYPE HINTS: Missing type hints = agent can't understand parameters
2. VAGUE INSTRUCTIONS: Agent won't know how to behave
3. COMPLEX TOOLS: Keep tools simple and focused
4. SILENT FAILURES: Always return status information
5. HARDCODED VALUES: Use parameters instead
6. OVER-ENGINEERING: Start simple, add features as needed
7. NO EXAMPLES: Instructions without examples are harder to follow
8. MIXING CONCERNS: Don't put multiple responsibilities in one tool

INSTRUCTION WRITING TIPS:
--------------------------
Good instruction structure:
1. WHO: Define the agent's role/persona
2. WHAT: List available tools and their purposes
3. HOW: Explain how to use tools (with examples)
4. WHEN: Describe when to use each tool
5. STYLE: Set the tone and communication style
"""

# ==============================================================================
# 8. COMMON PITFALLS
# ==============================================================================

"""
PITFALL 1: Missing Type Hints
------------------------------
❌ BAD:
def add_task(title, priority):  # No type hints!
    return {"task": title}

✅ GOOD:
def add_task(title: str, priority: str) -> dict:
    return {"task": title}

---

PITFALL 2: Returning Raw Strings Instead of Structured Data
------------------------------------------------------------
❌ BAD:
def get_user(user_id: int) -> str:
    return "User name: John"  # Hard for agent to parse

✅ GOOD:
def get_user(user_id: int) -> dict:
    return {"user_id": user_id, "name": "John", "email": "john@example.com"}

---

PITFALL 3: Vague Tool Descriptions
-----------------------------------
❌ BAD:
def process_data(data: str) -> dict:
    \"\"\"Processes data.\"\"\"  # What does this do?!
    ...

✅ GOOD:
def validate_email(email: str) -> dict:
    \"\"\"
    Validates an email address format and checks if domain exists.

    Args:
        email: Email address to validate

    Returns:
        dict: Contains 'valid' (bool) and 'message' (str) fields
    \"\"\"
    ...

---

PITFALL 4: Not Handling Errors
-------------------------------
❌ BAD:
def divide(a: float, b: float) -> float:
    return a / b  # Will crash on division by zero!

✅ GOOD:
def divide(a: float, b: float) -> dict:
    if b == 0:
        return {"status": "error", "message": "Cannot divide by zero"}
    return {"status": "success", "result": a / b}

---

PITFALL 5: Overly Complex Tools
--------------------------------
❌ BAD: One mega-tool that does everything
def manage_everything(action: str, data: dict) -> dict:
    if action == "create":
        ...
    elif action == "update":
        ...
    # 500 more lines...

✅ GOOD: Multiple focused tools
def create_record(name: str) -> dict: ...
def update_record(id: int, name: str) -> dict: ...
def delete_record(id: int) -> dict: ...
"""

# ==============================================================================
# 9. PRACTICE EXERCISES
# ==============================================================================

"""
EXERCISE 1: Build a Simple Agent
---------------------------------
Create an agent that helps with basic math operations.

Requirements:
- Tool: add_numbers(a, b) -> returns sum
- Tool: multiply_numbers(a, b) -> returns product
- Agent should handle questions like "What's 5 times 7?"

EXERCISE 2: Build a Note-Taking Agent
--------------------------------------
Create an agent that manages notes.

Requirements:
- Tool: create_note(title, content)
- Tool: list_notes()
- Tool: search_notes(keyword)
- Tool: delete_note(note_id)

EXERCISE 3: Build a Restaurant Recommendation Agent
----------------------------------------------------
Create an agent that recommends restaurants.

Requirements:
- Tool: find_restaurants(cuisine, price_range)
- Tool: get_restaurant_details(restaurant_id)
- Tool: save_favorite(restaurant_id)
- Agent should understand natural queries like "Find me a cheap Italian place"

EXERCISE 4: Enhance Your Running Agent
---------------------------------------
Look at my_agent/agent.py and add:
- Tool: cancel_run(title) -> cancels a planned run
- Tool: get_run_history() -> shows all past runs
- Tool: calculate_weekly_mileage() -> sums up week's distance
- Update instructions to handle these new capabilities

EXERCISE 5: Build a Multi-Step Agent
-------------------------------------
Create a travel planning agent that:
1. Takes user's destination and dates
2. Finds flights (mock)
3. Finds hotels (mock)
4. Creates an itinerary
5. Calculates total cost

This requires multiple tools working together!
"""

# ==============================================================================
# QUICK REFERENCE TEMPLATE
# ==============================================================================

"""
Copy this template to start a new agent:

import os
from dotenv import load_dotenv
from google.adk.agents.llm_agent import Agent

load_dotenv()

# Define your tools
def tool_one(param: str) -> dict:
    \"\"\"Tool description.\"\"\"
    return {"status": "success", "data": param}

def tool_two(param: int) -> dict:
    \"\"\"Tool description.\"\"\"
    return {"status": "success", "result": param * 2}

# Create your agent
my_agent = Agent(
    model=os.getenv('MODEL_ONE'),
    name='agent_name',
    description="Brief description of what this agent does",
    instruction=\"\"\"You are a [role].

TOOLS AVAILABLE:
- tool_one(param): Does X
- tool_two(param): Does Y

GUIDELINES:
1. Guideline one
2. Guideline two

EXAMPLES:
User: "Example input"
→ Call tool_one("example")
→ Respond: "Example output"

Be helpful and clear!\"\"\",
    tools=[tool_one, tool_two]
)

# Use the agent
# response = my_agent.run("Your query here")
# print(response)
"""

# ==============================================================================
# ADDITIONAL RESOURCES
# ==============================================================================

"""
GOOGLE ADK DOCUMENTATION:
- Official Docs: https://developers.google.com/adk
- API Reference: Check the installed package docs

RELATED CONCEPTS TO STUDY:
- Prompt Engineering
- Function Calling / Tool Use
- LangChain (similar framework)
- ReAct Pattern (Reasoning + Acting)
- Agent Architectures (reflexive, deliberative, hybrid)

NEXT STEPS:
1. Run the examples in this file
2. Complete the practice exercises
3. Enhance your running agent (my_agent/agent.py)
4. Build your own agent from scratch
5. Integrate real APIs (Strava, Google Maps, etc.)

Good luck building agents! 🚀
"""

if __name__ == "__main__":
    print("Google ADK Agent Walkthrough Loaded!")
    print("This is a reference file. Import components or copy patterns as needed.")
    print("\nTo test the task agent:")
    print("  response = task_agent.run('Add a task to buy milk')")
    print("  print(response)")

