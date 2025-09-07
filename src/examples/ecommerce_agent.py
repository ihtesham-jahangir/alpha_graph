# examples/ecommerce_agent.py
"""E-commerce bargaining agent using LangChain."""

import os
import sys

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.core import LangChainAgent

# Create e-commerce agent
agent = LangChainAgent(
    name="ecommerce",
    description="AI agent for e-commerce bargaining and customer service"
)

# Set up LLM after creating agent
def setup_llm():
    llm_provider = os.getenv("LLM_PROVIDER", "openai")
    
    if llm_provider == "openai":
        try:
            from langchain_openai import ChatOpenAI
            api_key = os.getenv("OPENAI_API_KEY")
            if api_key:
                agent.llm = ChatOpenAI(
                    model=os.getenv("OPENAI_GPT3_MODEL", "gpt-3.5-turbo"),
                    temperature=float(os.getenv("LLM_TEMPERATURE", "0.7")),
                    api_key=api_key
                )
                print("✅ OpenAI LLM configured")
            else:
                print("⚠️  OpenAI API key not found")
        except ImportError:
            print("⚠️  OpenAI provider not available")
    
    elif llm_provider == "anthropic":
        try:
            from langchain_anthropic import ChatAnthropic
            api_key = os.getenv("ANTHROPIC_API_KEY")
            if api_key:
                agent.llm = ChatAnthropic(
                    model=os.getenv("ANTHROPIC_HAIKU_MODEL", "claude-3-haiku-20240307"),
                    temperature=float(os.getenv("LLM_TEMPERATURE", "0.7")),
                    anthropic_api_key=api_key
                )
                print("✅ Anthropic LLM configured")
            else:
                print("⚠️  Anthropic API key not found")
        except ImportError:
            print("⚠️  Anthropic provider not available")
    
    else:
        print(f"⚠️  Unknown LLM provider: {llm_provider}")

# Setup LLM
setup_llm()

@agent.tool
def check_inventory(product_id: str) -> str:
    """Check product inventory levels."""
    inventory = {
        "IPHONE15": 15,
        "SAMSUNG_S24": 8,
        "MACBOOK_PRO": 3,
        "AIRPODS": 25,
        "PLAYSTATION5": 0
    }
    stock = inventory.get(product_id.upper(), 0)
    if stock > 0:
        return f"✅ Product {product_id} has {stock} units in stock"
    else:
        return f"❌ Product {product_id} is currently out of stock"

@agent.tool
def negotiate_price(product: str, current_price: float) -> str:
    """Negotiate product pricing based on various factors."""
    if current_price > 1000:
        discount = current_price * 0.15
        new_price = current_price - discount
        return f"🎉 Special offer! {product} for ${new_price:.2f} (saved ${discount:.2f}!)"
    elif current_price > 500:
        discount = current_price * 0.1
        new_price = current_price - discount
        return f"👍 Good deal! {product} for ${new_price:.2f} (saved ${discount:.2f}!)"
    else:
        return f"Sorry, {product} is already at the best price."

@agent.tool
def get_product_info(product_id: str) -> str:
    """Get detailed product information."""
    products = {
        "IPHONE15": {"name": "iPhone 15", "price": 999, "description": "Latest Apple smartphone with advanced camera system"},
        "SAMSUNG_S24": {"name": "Samsung Galaxy S24", "price": 899, "description": "Flagship Android smartphone with AI features"},
        "MACBOOK_PRO": {"name": "MacBook Pro", "price": 1999, "description": "Professional laptop for creative work"},
        "AIRPODS": {"name": "AirPods Pro", "price": 249, "description": "Wireless earbuds with active noise cancellation"}
    }
    
    product_info = products.get(product_id.upper())
    if product_info:
        return f"📱 {product_info['name']}\nPrice: ${product_info['price']}\nDescription: {product_info['description']}"
    else:
        return f"❌ Product {product_id} not found"

if __name__ == "__main__":
    print("Starting E-commerce Bargaining Agent...")
    print("Endpoints available:")
    print("  POST /ecommerce/chat")
    print("  GET  /ecommerce/tools")
    print("  POST /ecommerce/tools/{tool_name}")
    print("  GET  /ecommerce/health")
    
    if not agent.llm:
        print("⚠️  Warning: LLM not configured. Please set LLM_PROVIDER and API keys.")
        print("Example: export LLM_PROVIDER=openai && export OPENAI_API_KEY=your-key")
    
    agent.deploy(port=int(os.getenv("PORT", 8001)))