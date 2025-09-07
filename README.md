 Alpha Agent Framework

A powerful yet simple framework for building AI agents with minimal code.  
Combines **LangChain**, **LangGraph**, and **FastAPI** to provide **zero-boilerplate agent creation** with auto-generated REST APIs.

---

## 🚀 Features

- **Zero-boilerplate agent creation** – Focus on business logic, not infrastructure
- **Simple tool registration** – Add tools with a single decorator `@agent.tool`
- **Auto-generated REST APIs** – Production-ready FastAPI endpoints
- **Multi-LLM support** – OpenAI, Anthropic, Google, Ollama, and custom providers
- **Built-in documentation** – Swagger/OpenAPI docs automatically generated
- **Conversation memory** – Stateful interactions with session support
- **Tool chaining** – Complex workflows with multiple tool calls
- **Easy deployment** – Single-line deployment with `agent.deploy()`

---

## 📦 Installation

### Using Poetry (Recommended)

```bash
# Create new project
mkdir my-agent-project
cd my-agent-project
poetry init

# Add dependencies
poetry add langchain langchain-openai langchain-anthropic langchain-google-genai langgraph fastapi uvicorn python-dotenv

# Or clone this repository
git clone https://github.com/your-username/langchain-agent-framework.git
cd langchain-agent-framework
poetry install
```

### Using pip

```bash
pip install langchain langchain-openai langchain-anthropic langchain-google-genai langgraph fastapi uvicorn python-dotenv
```

---

## 🚀 Quick Start

### 1. Set up environment variables

Create a `.env` file:

```env
LLM_PROVIDER=openai
OPENAI_API_KEY=your-openai-api-key-here
LLM_MODEL=gpt-3.5-turbo
PORT=8000
```

### 2. Create your first agent

```python
# my_agent.py
from src.core import LangChainAgent
from langchain_openai import ChatOpenAI
import os

# Create agent
agent = LangChainAgent(
    name="myagent",
    description="My awesome AI agent"
)

# Configure LLM
agent.llm = ChatOpenAI(
    model="gpt-3.5-turbo",
    temperature=0.7,
    api_key=os.getenv("OPENAI_API_KEY")
)

# Add your tools
@agent.tool
def greet(name: str) -> str:
    """Greet a person by name."""
    return f"Hello, {name}! Nice to meet you."

@agent.tool
def add_numbers(a: int, b: int) -> int:
    """Add two numbers together."""
    return a + b

# Deploy with one line!
if __name__ == "__main__":
    agent.deploy(port=8000)
```

### 3. Run your agent

```bash
python my_agent.py
```

Your agent is now available at:

- API Docs: [http://localhost:8000/docs](http://localhost:8000/docs)  
- Chat Endpoint: [http://localhost:8000/myagent/chat](http://localhost:8000/myagent/chat)  
- Tools List: [http://localhost:8000/myagent/tools](http://localhost:8000/myagent/tools)  

---

## 🛠️ Multi-LLM Support

### OpenAI
```env
LLM_PROVIDER=openai
OPENAI_API_KEY=your-key-here
LLM_MODEL=gpt-4
```

### Anthropic
```env
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=your-key-here
LLM_MODEL=claude-3-sonnet-20240229
```

### Google Gemini
```env
LLM_PROVIDER=google
GOOGLE_API_KEY=your-key-here
LLM_MODEL=gemini-pro
```

### Ollama (Local)
```env
LLM_PROVIDER=ollama
LLM_MODEL=llama2
```

---

## 📋 Example Agents

### E-commerce Agent
```python
# examples/ecommerce_agent.py
from src.core import LangChainAgent

agent = LangChainAgent("ecommerce", "E-commerce assistant")

@agent.tool
def check_inventory(product_id: str) -> str:
    """Check product inventory levels."""
    inventory = {"IPHONE15": 15, "MACBOOK": 3}
    stock = inventory.get(product_id.upper(), 0)
    return f"✅ Product {product_id} has {stock} units in stock"

@agent.tool
def negotiate_price(product: str, current_price: float) -> str:
    """Negotiate product pricing."""
    if current_price > 1000:
        discount = current_price * 0.15
        return f"🎉 Special offer! {product} for ${current_price - discount:.2f}"
    return f"Sorry, {product} is already at best price"

if __name__ == "__main__":
    agent.deploy(port=8001)
```

### Customer Support Agent
```python
# examples/support_agent.py
from src.core import LangChainAgent

agent = LangChainAgent("support", "Customer support assistant")

@agent.tool
def handle_refund(ticket_id: str) -> str:
    """Process refund requests."""
    return f"✅ Refund ticket {ticket_id} has been approved"

@agent.tool
def escalate_issue(issue_type: str) -> str:
    """Escalate complex issues."""
    return f"🚨 Issue '{issue_type}' has been escalated to specialists"

if __name__ == "__main__":
    agent.deploy(port=8002)
```

---

## 🌐 API Endpoints

Each agent automatically gets these endpoints:

- **POST /{agent_name}/chat** – Main chat interface  
- **GET /{agent_name}/tools** – List available tools  
- **POST /{agent_name}/tools/{tool_name}** – Execute a tool  
- **GET /{agent_name}/health** – Health check  

---

## 🏗️ Creating Tools

### Basic Tool
```python
@agent.tool
def my_tool(param: str) -> str:
    """Tool description shown to the LLM."""
    return f"Processed: {param}"
```

### Tool with Multiple Parameters
```python
@agent.tool
def complex_tool(name: str, age: int, active: bool = True) -> dict:
    return {
        "name": name,
        "age": age,
        "status": "active" if active else "inactive"
    }
```

### Async Tool
```python
@agent.tool
async def fetch_data(url: str) -> str:
    import aiohttp
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            return await response.text()
```

---

## 🚢 Deployment

### Local Development
```bash
python your_agent.py
uvicorn src.core:app --reload --port 8000
```

### Production
```bash
python your_agent.py
uvicorn src.core:app --host 0.0.0.0 --port 8000 --workers 4
```

### Docker
```dockerfile
FROM python:3.9-slim
WORKDIR /app

COPY pyproject.toml poetry.lock ./
RUN pip install poetry && poetry install --no-dev

COPY . .

EXPOSE 8000
CMD ["poetry", "run", "python", "your_agent.py"]
```

---

## 📁 Project Structure

```
langchain-agent-framework/
├── pyproject.toml
├── README.md
├── .env
├── src/
│   ├── __init__.py
│   └── core.py          # Framework core
├── examples/
│   ├── ecommerce_agent.py
│   ├── support_agent.py
│   ├── research_agent.py
│   └── react_agent.py
└── tests/
    └── test_framework.py
```

---

## 🔧 Environment Variables

```env
# LLM Provider (openai, anthropic, google, ollama, custom)
LLM_PROVIDER=openai

# API Keys
OPENAI_API_KEY=your-openai-key
ANTHROPIC_API_KEY=your-anthropic-key
GOOGLE_API_KEY=your-google-key

# Model Selection
LLM_MODEL=gpt-3.5-turbo
LLM_TEMPERATURE=0.7

# Server Configuration
PORT=8000
HOST=0.0.0.0
```

---

## 🧪 Testing

```bash
poetry run pytest

# Test an agent
curl -X POST "http://localhost:8000/ecommerce/chat"   -H "Content-Type: application/json"   -d '{"message": "Hello!"}'
```

---

## 📚 Advanced Features

- **State Management**
```python
agent_state = {"user_data": {}, "session_info": {}}
```

- **Tool Chaining**
```python
@agent.tool
def complex_workflow(data: dict) -> str:
    result1 = process_data(data)
    result2 = analyze_result(result1)
    return format_output(result2)
```

- **Session Support**
```python
# Conversations maintain context
# Pass session_id in chat requests
```

---

## 🤝 Contributing

1. Fork the repository  
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)  
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)  
4. Push to the branch (`git push origin feature/AmazingFeature`)  
5. Open a Pull Request  

---

## 📄 License

This project is licensed under the **MIT License** – see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **LangChain** – for the amazing LLM framework  
- **LangGraph** – for agent orchestration  
- **FastAPI** – for the web framework  
- All the open-source contributors who make this possible ❤️  

---

## 🆘 Support

📧 Email: [ihteshamjahangir21@gmail.com]  
🐛 Issues: GitHub Issues  
💬 Discussions: GitHub Discussions  

---

Built with ❤️ using **LangChain**, **LangGraph**, and **FastAPI**
