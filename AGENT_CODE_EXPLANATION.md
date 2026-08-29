# Multi-Tool AI Agent Code Explanation

## Table of Contents
1. [Imports and Setup](#imports-and-setup)
2. [Environment Configuration](#environment-configuration)
3. [Tool 1: Weather Fetcher](#tool-1-weather-fetcher)
4. [Tool 2: Calculator](#tool-2-calculator)
5. [Tool 3: Wikipedia Search](#tool-3-wikipedia-search)
6. [Agent Creation](#agent-creation)
7. [Main Event Loop](#main-event-loop)

---

## Imports and Setup

### Code Section:
```python
import requests
import math
import os
from pathlib import Path
from dotenv import load_dotenv
```

### Explanation:

| Import | Purpose |
|--------|---------|
| **requests** | HTTP library to make API calls to external services (Open-Meteo, Wikipedia) |
| **math** | Python's standard math library providing functions like `sqrt()`, `sin()`, `cos()`, etc. |
| **os** | Allows access to environment variables (like `GROQ_API_KEY`) |
| **pathlib.Path** | Modern path handling in Python, used to find the `.env` file location |
| **python-dotenv** | Loads environment variables from `.env` files into `os.environ` |

**Why these imports matter:**
- `requests` enables communication with third-party APIs
- `math` provides scientific calculation capabilities
- `os` and `pathlib` handle file system operations securely
- `dotenv` keeps API keys safe by loading them from `.env` instead of hardcoding

---

## Environment Configuration

### Code Section:
```python
# Load environment variables FIRST, before any imports
# Explicitly load from project directory's .env file
env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path, override=True)

# Verify API key is loaded
groq_api_key = os.getenv("GROQ_API_KEY")
if not groq_api_key:
    raise ValueError(f"GROQ_API_KEY not found in {env_path}")

# Now import and initialize LangChain
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langgraph.prebuilt import create_react_agent

# Initialize Groq client - will use GROQ_API_KEY from environment
llm = ChatGroq(model="openai/gpt-oss-120b")
```

### Detailed Breakdown:

#### 1. **Finding and Loading .env File**
```python
env_path = Path(__file__).parent / ".env"
```
- `Path(__file__)` = full path to current script (agent.py)
- `.parent` = directory containing the script
- `/ ".env"` = path object pointing to `.env` file
- Result: `/path/to/Agent_AI_1/.env`

#### 2. **Loading Environment Variables**
```python
load_dotenv(dotenv_path=env_path, override=True)
```
- **`dotenv_path=env_path`**: Explicitly tell dotenv where to find the file
- **`override=True`**: Force .env values to override any existing environment variables
- **Why this matters**: Ensures consistent behavior even if terminal has cached old API keys

#### 3. **Validating API Key**
```python
groq_api_key = os.getenv("GROQ_API_KEY")
if not groq_api_key:
    raise ValueError(f"GROQ_API_KEY not found in {env_path}")
```
- Retrieves the API key from environment
- Raises immediate error if missing (fail-fast approach)
- Prevents runtime errors later when trying to call Groq API

#### 4. **Initializing the LLM**
```python
llm = ChatGroq(model="openai/gpt-oss-120b")
```
- Creates ChatGroq instance
- Uses `openai/gpt-oss-120b` model (alternative to llama-3.3-70b)
- Automatically reads `GROQ_API_KEY` from environment
- Ready to process natural language queries

**Import Order Matters:**
⚠️ LangChain imports come AFTER `load_dotenv()` to ensure API key is loaded before initializing ChatGroq

---

## Tool 1: Weather Fetcher

### Code Section:
```python
@tool
def get_weather(city: str) -> str:
    """
    Fetches the current temperature for a given city using the Open-Meteo API.
    
    Args:
        city: The name of the city (e.g., 'London', 'New York')
    
    Returns:
        A string with the current temperature and weather information.
    """
```

### What Does `@tool` Do?

```
┌─────────────────────────┐
│   Python Function       │
│   get_weather()         │
└───────────┬─────────────┘
            │
            ▼ (apply @tool decorator)
┌─────────────────────────┐
│   LangChain Tool        │
│   Callable by Agent     │
└─────────────────────────┘
```

The `@tool` decorator from `langchain_core.tools`:
- Converts a regular Python function into a callable tool
- Makes the function discoverable by the AI agent
- Extracts docstring as tool description
- Handles type hints for parameter validation

---

### Step-by-Step Execution Flow:

#### **Step 1: Geocoding (Convert City Name to Coordinates)**

```python
try:
    # Using Open-Meteo Geocoding API to get coordinates
    geo_url = "https://geocoding-api.open-meteo.com/v1/search"
    geo_params = {"name": city, "count": 1, "language": "en", "format": "json"}
    geo_response = requests.get(geo_url, params=geo_params, timeout=5)
    geo_response.raise_for_status()
    geo_data = geo_response.json()
```

**What happens:**
1. Constructs URL for Open-Meteo Geocoding API
2. Sends GET request with parameters:
   - `name`: User's city input (e.g., "London")
   - `count`: Limit to 1 result (most relevant)
   - `language`: Return results in English
   - `format`: JSON response format
3. `raise_for_status()`: Raises exception if HTTP error (404, 500, etc.)
4. `geo_response.json()`: Parses JSON response

**Example Response:**
```json
{
  "results": [
    {
      "name": "London",
      "latitude": 51.5085,
      "longitude": -0.1257,
      "country": "United Kingdom"
    }
  ]
}
```

#### **Step 2: Validate City Found**

```python
if "results" not in geo_data or not geo_data["results"]:
    return f"City '{city}' not found."

result = geo_data["results"][0]
latitude = result["latitude"]
longitude = result["longitude"]
city_name = result["name"]
country = result.get("country", "")
```

- Check if results exist
- Extract coordinates and city info from first result
- Store for next API call

#### **Step 3: Fetch Weather Data (Using Coordinates)**

```python
# Using Open-Meteo Weather API
weather_url = "https://api.open-meteo.com/v1/forecast"
weather_params = {
    "latitude": latitude,
    "longitude": longitude,
    "current": "temperature_2m,weather_code,humidity,wind_speed_10m",
    "temperature_unit": "celsius"
}
weather_response = requests.get(weather_url, params=weather_params, timeout=5)
weather_response.raise_for_status()
weather_data = weather_response.json()
```

**Parameters:**
- **latitude/longitude**: From geocoding step
- **current**: What data to fetch (temperature, humidity, wind speed)
- **temperature_unit**: Celsius for this project

**Example Response:**
```json
{
  "current": {
    "temperature_2m": 15.2,
    "humidity": 72,
    "wind_speed_10m": 12.5
  }
}
```

#### **Step 4: Extract and Format Results**

```python
current = weather_data.get("current", {})
temp = current.get("temperature_2m", "N/A")
humidity = current.get("humidity", "N/A")
wind_speed = current.get("wind_speed_10m", "N/A")

return f"Weather in {city_name}, {country}: Temperature {temp}°C, Humidity {humidity}%, Wind Speed {wind_speed} km/h"
```

- Safely extract values with `.get()` (returns "N/A" if key missing)
- Format as human-readable string
- Return to agent

**Example Output:**
```
Weather in London, United Kingdom: Temperature 15.2°C, Humidity 72%, Wind Speed 12.5 km/h
```

#### **Error Handling**

```python
except requests.exceptions.RequestException as e:
    return f"Error fetching weather data: {str(e)}"
except Exception as e:
    return f"An error occurred: {str(e)}"
```

- **RequestException**: Network/API errors (timeout, connection failed, invalid response)
- **General Exception**: Any other unexpected errors
- Returns error message instead of crashing

---

## Tool 2: Calculator

### Code Section:
```python
@tool
def calculate(expression: str) -> str:
    """
    Evaluates a mathematical expression and returns the result.
    
    Args:
        expression: A mathematical expression (e.g., '2 + 2', 'sqrt(16)', 'sin(0)')
    
    Returns:
        The result of the calculation or an error message.
    """
```

### Security-First Approach: Restricted Namespace

This tool uses **safe evaluation** instead of raw `eval()`:

```python
try:
    # Safe evaluation with math functions available
    safe_dict = {
        "sqrt": math.sqrt,
        "sin": math.sin,
        "cos": math.cos,
        "tan": math.tan,
        "pi": math.pi,
        "e": math.e,
        "log": math.log,
        "log10": math.log10,
        "exp": math.exp,
        "abs": abs,
        "pow": pow,
        "__builtins__": {}
    }
    result = eval(expression, safe_dict)
    return f"Result: {result}"
```

### Why This Matters:

#### ❌ **Dangerous (Raw eval):**
```python
eval("__import__('os').system('rm -rf /')")  # DANGEROUS!
```

#### ✅ **Safe (Restricted namespace):**
```python
eval("2 + 2", {"__builtins__": {}})  # Only math operations allowed
```

**The `safe_dict` contains:**

| Function | Example | Result |
|----------|---------|--------|
| `sqrt` | `sqrt(16)` | `4.0` |
| `sin` | `sin(0)` | `0.0` |
| `cos` | `cos(0)` | `1.0` |
| `tan` | `tan(0)` | `0.0` |
| `pi` | `pi` | `3.14159...` |
| `e` | `e` | `2.71828...` |
| `log` | `log(10)` | `2.302...` |
| `exp` | `exp(1)` | `2.71828...` |
| `abs` | `abs(-5)` | `5` |
| `pow` | `pow(2, 3)` | `8` |

**`"__builtins__": {}`** = Disables access to built-in functions like `open()`, `exec()`, etc.

### Error Handling:

```python
except ZeroDivisionError:
    return "Error: Division by zero"
except ValueError as e:
    return f"Error: {str(e)}"
except Exception as e:
    return f"Error evaluating expression: {str(e)}"
```

| Error Type | Example | Response |
|------------|---------|----------|
| **ZeroDivisionError** | `1/0` | "Error: Division by zero" |
| **ValueError** | `sqrt(-1)` | "Error: math domain error" |
| **Other exceptions** | Malformed input | "Error evaluating expression: ..." |

### Example Usage Flow:

```
User Input: "What is the square root of 144?"
    ↓
Agent calls: calculate("sqrt(144)")
    ↓
eval("sqrt(144)", safe_dict)
    ↓
Output: "Result: 12.0"
    ↓
Agent returns: "The square root of 144 is 12."
```

---

## Tool 3: Wikipedia Search

### Code Section:
```python
@tool
def search_wikipedia(query: str) -> str:
    """
    Searches Wikipedia for a query and returns a 2-sentence summary.
    
    Args:
        query: The search query
    
    Returns:
        A 2-sentence summary from Wikipedia or an error message.
    """
```

### Step-by-Step Execution:

#### **Step 1: Prepare Wikipedia API Request**

```python
try:
    url = "https://en.wikipedia.org/w/api.php"
    params = {
        "action": "query",
        "format": "json",
        "titles": query,
        "prop": "extracts",
        "explaintext": True,
        "exintro": True,
        "redirects": 1
    }
```

**Parameters Explained:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| **action** | `query` | Request data from Wikipedia |
| **format** | `json` | Return JSON format |
| **titles** | User input | The article to fetch |
| **prop** | `extracts` | Get article text content |
| **explaintext** | `True` | Return plain text (no markup) |
| **exintro** | `True` | Only return intro section |
| **redirects** | `1` | Follow redirect pages |

#### **Step 2: Make API Call**

```python
response = requests.get(url, params=params, timeout=5)
response.raise_for_status()
data = response.json()
```

- `timeout=5`: Fail if server doesn't respond in 5 seconds
- `raise_for_status()`: Raise exception on HTTP errors
- Parse response as JSON

**Example Response Structure:**
```json
{
  "query": {
    "pages": {
      "12345": {
        "title": "Albert Einstein",
        "extract": "Albert Einstein was a German-born theoretical physicist..."
      }
    }
  }
}
```

#### **Step 3: Validate Results**

```python
pages = data.get("query", {}).get("pages", {})
if not pages:
    return f"No Wikipedia page found for '{query}'."

page = list(pages.values())[0]

if "missing" in page:
    return f"No Wikipedia page found for '{query}'."
```

- Navigate nested JSON structure safely
- Check if page exists
- If key "missing" exists in page, Wikipedia didn't find it

#### **Step 4: Extract and Limit to 2 Sentences**

```python
extract = page.get("extract", "No extract available.")

# Limit to 2 sentences
sentences = extract.split(".")
summary = ".".join(sentences[:2]).strip()
if summary and not summary.endswith("."):
    summary += "."

return summary if summary else f"No summary available for '{query}'."
```

**Example:**

Input extract:
```
"Albert Einstein was born in 1879. He developed the theory of relativity. He won the Nobel Prize. He died in 1955."
```

Process:
```
split(".")  → ["Albert Einstein was born in 1879", " He developed the theory of relativity", " He won the Nobel Prize", " He died in 1955", ""]
[:2]        → ["Albert Einstein was born in 1879", " He developed the theory of relativity"]
".".join()  → "Albert Einstein was born in 1879. He developed the theory of relativity"
strip()     → "Albert Einstein was born in 1879. He developed the theory of relativity"
+ "."       → "Albert Einstein was born in 1879. He developed the theory of relativity."
```

#### **Error Handling**

```python
except requests.exceptions.RequestException as e:
    return f"Error fetching Wikipedia data: {str(e)}"
except Exception as e:
    return f"An error occurred: {str(e)}"
```

---

## Agent Creation

### Code Section:
```python
# Create tools list
tools = [get_weather, calculate, search_wikipedia]

# Create the agent
agent_executor = create_react_agent(llm, tools)
```

### What is ReAct?

**ReAct** = **Reasoning + Acting**

```
┌────────────────────────────────────────────┐
│          User Query                        │
│     "What's the weather in London?"        │
└────────────────┬──────────────────────────┘
                 │
                 ▼
┌────────────────────────────────────────────┐
│  LLM (Reasoning Step)                      │
│  "I need to get weather for London"        │
│  "I'll use get_weather tool"               │
└────────────────┬──────────────────────────┘
                 │
                 ▼
┌────────────────────────────────────────────┐
│  Acting Step: Call Tool                    │
│  get_weather("London")                     │
│  Returns: "Weather in London: 15°C..."     │
└────────────────┬──────────────────────────┘
                 │
                 ▼
┌────────────────────────────────────────────┐
│  LLM Reasoning Again                       │
│  "I have the weather data, now format it"  │
└────────────────┬──────────────────────────┘
                 │
                 ▼
┌────────────────────────────────────────────┐
│  Final Response                            │
│  "The weather in London is 15°C with..."   │
└────────────────────────────────────────────┘
```

### How `create_react_agent` Works:

```python
agent_executor = create_react_agent(llm, tools)
```

**Parameters:**
- **llm**: The language model (ChatGroq)
- **tools**: List of available tools `[get_weather, calculate, search_wikipedia]`

**What it creates:**
- An agent that can:
  1. Understand user queries
  2. Decide which tool to use (or none)
  3. Call the tool with appropriate parameters
  4. Receive results and refine response
  5. Return formatted answer to user

---

## Main Event Loop

### Code Section:
```python
def run_agent():
    """
    Main loop that takes user input and sends it to the agent.
    """
    print("=" * 80)
    print("Multi-Tool AI Agent (LangGraph + ChatGroq)")
    print("=" * 80)
    print("\nAvailable tools:")
    print("  1. get_weather(city) - Get current weather for a city")
    print("  2. calculate(expression) - Evaluate mathematical expressions")
    print("  3. search_wikipedia(query) - Search Wikipedia for information")
    print("\nType 'exit' to quit.\n")
    
    while True:
        try:
            user_input = input("You: ").strip()
            
            if user_input.lower() == "exit":
                print("Exiting agent. Goodbye!")
                break
            
            if not user_input:
                print("Please enter a valid input.\n")
                continue
            
            # Run the agent
            print("\nAgent is processing...\n")
            result = agent_executor.invoke({"messages": [{"role": "user", "content": user_input}]})
            
            # Extract and print the final response
            if "messages" in result:
                messages = result["messages"]
                # Get the last message from the agent
                for msg in reversed(messages):
                    if hasattr(msg, "content") and msg.content:
                        print(f"Agent: {msg.content}\n")
                        break
            
            print("-" * 80)
            print()
        
        except KeyboardInterrupt:
            print("\n\nAgent interrupted. Exiting.")
            break
        except Exception as e:
            print(f"Error: {str(e)}\n")
            print("-" * 80)
            print()
```

### Loop Flow Diagram:

```
┌──────────────────────────┐
│  Display Welcome Banner  │
│  Show Available Tools    │
└──────────────┬───────────┘
               │
               ▼
┌──────────────────────────┐
│  Infinite Loop Starts    │
│  (while True)            │
└──────────────┬───────────┘
               │
               ▼
┌──────────────────────────────┐
│  Read User Input            │
│  input("You: ")             │
└──────────────┬───────────────┘
               │
        ┌──────┴──────┐
        │             │
        ▼             ▼
   "exit"?      Empty?
     YES          YES
     │            │
     │            └─────────────────┐
     │                              │
     ▼                              ▼
  Break          Print Error, Continue
  Loop           
     │
     ├─────────────────────────┐
     │                         │
     ▼                         ▼
  Goodbye            invoke({"messages": [...]})
                              │
                              ▼
                     ┌────────────────────┐
                     │ Agent Processes    │
                     │ - Calls tools if   │
                     │   needed           │
                     │ - Formats response │
                     └────────┬───────────┘
                              │
                              ▼
                     ┌──────────────────────┐
                     │ Extract Last Message │
                     │ Print to User        │
                     └────────┬─────────────┘
                              │
                              ▼
                     Print Separator Line
                              │
                              └──────────┐
                                         │
                                         ▼
                            Loop Back to Input
```

### Step-by-Step Breakdown:

#### **1. User Input**
```python
user_input = input("You: ").strip()
```
- Waits for user to type and press Enter
- `.strip()` removes leading/trailing whitespace

#### **2. Exit Check**
```python
if user_input.lower() == "exit":
    print("Exiting agent. Goodbye!")
    break
```
- Case-insensitive check for "exit"
- `break` exits the `while True` loop

#### **3. Empty Input Check**
```python
if not user_input:
    print("Please enter a valid input.\n")
    continue
```
- Prevents agent from processing empty strings
- `continue` skips to next iteration

#### **4. Invoke Agent**
```python
print("\nAgent is processing...\n")
result = agent_executor.invoke({"messages": [{"role": "user", "content": user_input}]})
```

**Message Format:**
```python
{
    "messages": [
        {
            "role": "user",          # Who sent it
            "content": user_input    # What they said
        }
    ]
}
```

#### **5. Extract Response**
```python
if "messages" in result:
    messages = result["messages"]
    # Get the last message from the agent
    for msg in reversed(messages):
        if hasattr(msg, "content") and msg.content:
            print(f"Agent: {msg.content}\n")
            break
```

**Why iterate in reverse?**
- Agent may return multiple messages
- The last message with content is the final response
- Earlier messages might be tool calls or intermediate thoughts

**Example result structure:**
```python
{
    "messages": [
        {"role": "user", "content": "What's the weather in London?"},
        {"role": "assistant", "content": "I'll check the weather for London..."},
        {"role": "tool", "content": "Weather in London: 15°C..."},
        {"role": "assistant", "content": "The weather in London is..."}  # ← Final message
    ]
}
```

#### **6. Error Handling**

```python
except KeyboardInterrupt:
    print("\n\nAgent interrupted. Exiting.")
    break
except Exception as e:
    print(f"Error: {str(e)}\n")
    print("-" * 80)
```

- **KeyboardInterrupt**: User presses Ctrl+C
- **General Exception**: Any other errors don't crash the loop

---

## Complete Interaction Example

### User: "What is sqrt(256) and tell me about Python"

```
1. LOOP ITERATION 1
   Input: "What is sqrt(256) and tell me about Python"
   
   Agent Reasoning:
   - First part: Mathematical question → Use calculate("sqrt(256)")
   - Second part: Information request → Use search_wikipedia("Python")
   
   Tool Calls:
   - calculate("sqrt(256)") → "Result: 16.0"
   - search_wikipedia("Python") → "Python is a high-level programming language..."
   
   Output: "The square root of 256 is 16. Python is a high-level programming 
            language known for its simplicity and readability..."

2. PRINT SEPARATOR
   "────────────────────────────────────────────────────────────────────────────"

3. LOOP ITERATION 2
   Input: "What's the weather in Tokyo?"
   
   Agent Reasoning:
   - Weather query → Use get_weather("Tokyo")
   
   Tool Call:
   - get_weather("Tokyo") → "Weather in Tokyo, Japan: Temperature 28°C..."
   
   Output: "The weather in Tokyo is 28°C with 65% humidity and wind speed of 5 km/h."

4. LOOP ITERATION 3
   Input: "exit"
   
   Output: "Exiting agent. Goodbye!"
   Loop breaks, program ends
```

---

## Key Concepts Summary

| Concept | Meaning | Example |
|---------|---------|---------|
| **@tool decorator** | Marks function as callable by agent | `@tool def get_weather()` |
| **ReAct pattern** | Agent reasons → acts → observes → repeats | Decide tool → Call tool → Process result |
| **Restricted namespace** | Only allowed functions in eval | `{"sqrt": math.sqrt, "__builtins__": {}}` |
| **Message format** | Structured data agent expects | `{"messages": [{"role": "user", "content": "..."}]}` |
| **Fail-fast** | Catch errors early before they compound | Check API key on startup |
| **Error handling** | Gracefully handle failures | Return error message instead of crashing |

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                      User (Command Line)                    │
└────────────────────────┬──────────────────────────────────┘
                         │
                         ▼
        ┌────────────────────────────────┐
        │  run_agent() Event Loop        │
        │  (Handles user input)          │
        └────────────┬───────────────────┘
                     │
                     ▼
        ┌────────────────────────────────┐
        │  agent_executor.invoke()       │
        │  (LangGraph Agent)             │
        └────────────┬───────────────────┘
                     │
        ┌────────────┴────────────────────┐
        │                                 │
        ▼                                 ▼
    ┌─────────────────┐        ┌──────────────────────┐
    │  ChatGroq LLM   │        │ Tool Selection       │
    │ (openai/gpt-    │        │ & Execution          │
    │  oss-120b)      │        │                      │
    └────────┬────────┘        └──────────┬───────────┘
             │                           │
             └─────────────┬─────────────┘
                          │
                          ▼
                  ┌───────────────────┐
                  │  Three Tools:     │
                  │ 1. get_weather    │
                  │ 2. calculate      │
                  │ 3. search_wiki    │
                  └───────────────────┘
                          │
        ┌───────────────┬─┴───────────────┐
        │               │                 │
        ▼               ▼                 ▼
   Open-Meteo      Math eval         Wikipedia
   Weather API     (safe eval)         API
```

---

## Conclusion

This agent implements a sophisticated AI system using:
- **LangChain** for tool integration
- **LangGraph** for ReAct orchestration
- **Groq** for fast LLM inference
- **External APIs** for real-world data
- **Python** for flexible scripting

Each component works together to create an interactive assistant that can reason, decide which tool to use, execute that tool, and provide natural language responses to users.

