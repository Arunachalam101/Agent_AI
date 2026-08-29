import requests
import math
import os
from pathlib import Path
from dotenv import load_dotenv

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


# Tool 1: Get Weather
@tool
def get_weather(city: str) -> str:
    """
    Fetches the current temperature for a given city using the Open-Meteo API.
    
    Args:
        city: The name of the city (e.g., 'London', 'New York')
    
    Returns:
        A string with the current temperature and weather information.
    """
    try:
        # Using Open-Meteo Geocoding API to get coordinates
        geo_url = "https://geocoding-api.open-meteo.com/v1/search"
        geo_params = {"name": city, "count": 1, "language": "en", "format": "json"}
        geo_response = requests.get(geo_url, params=geo_params, timeout=5)
        geo_response.raise_for_status()
        geo_data = geo_response.json()
        
        if "results" not in geo_data or not geo_data["results"]:
            return f"City '{city}' not found."
        
        result = geo_data["results"][0]
        latitude = result["latitude"]
        longitude = result["longitude"]
        city_name = result["name"]
        country = result.get("country", "")
        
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
        
        current = weather_data.get("current", {})
        temp = current.get("temperature_2m", "N/A")
        humidity = current.get("humidity", "N/A")
        wind_speed = current.get("wind_speed_10m", "N/A")
        
        return f"Weather in {city_name}, {country}: Temperature {temp}°C, Humidity {humidity}%, Wind Speed {wind_speed} km/h"
    
    except requests.exceptions.RequestException as e:
        return f"Error fetching weather data: {str(e)}"
    except Exception as e:
        return f"An error occurred: {str(e)}"


# Tool 2: Calculate
@tool
def calculate(expression: str) -> str:
    """
    Evaluates a mathematical expression and returns the result.
    
    Args:
        expression: A mathematical expression (e.g., '2 + 2', 'sqrt(16)', 'sin(0)')
    
    Returns:
        The result of the calculation or an error message.
    """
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
    except ZeroDivisionError:
        return "Error: Division by zero"
    except ValueError as e:
        return f"Error: {str(e)}"
    except Exception as e:
        return f"Error evaluating expression: {str(e)}"


# Tool 3: Search Wikipedia
@tool
def search_wikipedia(query: str) -> str:
    """
    Searches Wikipedia for a query and returns a 2-sentence summary.
    
    Args:
        query: The search query
    
    Returns:
        A 2-sentence summary from Wikipedia or an error message.
    """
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
        response = requests.get(url, params=params, timeout=5)
        response.raise_for_status()
        data = response.json()
        
        pages = data.get("query", {}).get("pages", {})
        if not pages:
            return f"No Wikipedia page found for '{query}'."
        
        page = list(pages.values())[0]
        
        if "missing" in page:
            return f"No Wikipedia page found for '{query}'."
        
        extract = page.get("extract", "No extract available.")
        
        # Limit to 2 sentences
        sentences = extract.split(".")
        summary = ".".join(sentences[:2]).strip()
        if summary and not summary.endswith("."):
            summary += "."
        
        return summary if summary else f"No summary available for '{query}'."
    
    except requests.exceptions.RequestException as e:
        return f"Error fetching Wikipedia data: {str(e)}"
    except Exception as e:
        return f"An error occurred: {str(e)}"


# Create tools list
tools = [get_weather, calculate, search_wikipedia]

# Create the agent
agent_executor = create_react_agent(llm, tools)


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


if __name__ == "__main__":
    run_agent()
