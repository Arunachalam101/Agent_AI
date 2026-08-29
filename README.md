# Multi-Tool AI Agent with LangGraph and ChatGroq

A powerful AI agent built with LangGraph and ChatGroq (openai/gpt-oss-120b) that can execute multiple tools to help you with various tasks.

## Features

- **3 Integrated Tools:**
  1. **get_weather(city)** - Fetches current temperature and weather conditions using the Open-Meteo API (no API key required)
  2. **calculate(expression)** - Evaluates mathematical expressions with support for functions like sqrt, sin, cos, log, etc.
  3. **search_wikipedia(query)** - Retrieves 2-sentence Wikipedia summaries

- **ReAct Agent Pattern** - Uses LangGraph's `create_react_agent` for intelligent tool selection and reasoning
- **Interactive CLI Loop** - Takes user input, processes with the agent, and displays results with separators
- **Python-Dotenv Integration** - Loads `GROQ_API_KEY` securely from .env file

## Installation

1. **Clone/Download the Project**
   ```bash
   cd Agent_AI_1
   ```

2. **Create a Python Virtual Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set Up Environment Variables**
   - Copy `.env.example` to `.env`
   - Add your GROQ API Key to `.env`:
     ```
     GROQ_API_KEY=your_actual_groq_api_key_here
     ```
   - Get your free API key from [Groq Console](https://console.groq.com)

## Usage

Run the agent:
```bash
python agent.py
```

### Example Interactions

```
You: What is the weather in London?
Agent: The current temperature in London is 15°C with 70% humidity...

---

You: Calculate the square root of 144
Agent: The square root of 144 is 12.0

---

You: Tell me about Albert Einstein
Agent: Albert Einstein was a theoretical physicist best known for developing...

---

You: exit
Exiting agent. Goodbye!
```

## Project Structure

```
Agent_AI_1/
├── agent.py           # Main agent code
├── requirements.txt   # Python dependencies
├── .env.example       # Example environment variables
├── .env               # Actual environment variables (create from .env.example)
└── README.md          # This file
```

## Technologies Used

- **LangGraph** - Multi-agent framework for building complex agent workflows
- **LangChain** - Framework for building applications with LLMs
- **ChatGroq** - Groq API integration for fast LLM inference
- **openai/gpt-oss-120b** - Open-source LLM model (or another available Groq model)
- **Open-Meteo API** - Free weather data (no key required)
- **Wikipedia API** - Free encyclopedia access
- **Python-Dotenv** - Environment variable management

## How It Works

1. **Tool Registration** - Three tools are decorated with `@tool` and registered with the agent
2. **Agent Creation** - `create_react_agent` builds a ReAct (Reasoning + Acting) agent
3. **User Input Loop** - Continuously accepts user queries
4. **Agent Processing** - The LLM decides which tools to use and chains them as needed
5. **Result Display** - Final responses are printed with separator lines

## Requirements

- Python 3.8+
- Groq API Key (free from [Groq Console](https://console.groq.com))
- Internet connection (for APIs: weather, Wikipedia, and LLM)

## Notes

- The agent uses the openai/gpt-oss-120b model, which is fast and powerful
- All external APIs used are free (Open-Meteo, Wikipedia, Groq has a free tier)
- The calculator supports: `+`, `-`, `*`, `/`, `**`, `sqrt()`, `sin()`, `cos()`, `tan()`, `log()`, `log10()`, `exp()`, `pow()`, etc.
- Type `exit` to gracefully exit the agent loop

## Troubleshooting

**Issue: "GROQ_API_KEY not found in .env file"**
- Make sure you've created a `.env` file (copy from `.env.example`)
- Verify your API key is correctly set

**Issue: "Module not found" errors**
- Run `pip install -r requirements.txt` again
- Activate your virtual environment

**Issue: Weather API not responding**
- The Open-Meteo API might be temporarily unavailable
- Check your internet connection

## License

MIT License - Feel free to use and modify!
