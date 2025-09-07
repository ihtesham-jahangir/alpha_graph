# examples/react_agent.py
"""React agent using LangChain - Reasoning, Acting, and Observing."""

import os
import sys
import json
from typing import Dict, Any, List

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

try:
    from src.core import LangChainAgent
except ImportError as e:
    print(f"Error importing core: {e}")
    # Fallback for development
    class LangChainAgent:
        def __init__(self, name: str, description: str, llm_model: str = ""):
            self.name = name
            self.description = description
            self.llm_model = llm_model
            self.tools = []
            self.llm = None
            
        def tool(self, func):
            self.tools.append(func)
            return func
            
        def deploy(self, port: int = 8000):
            print(f"Agent {self.name} would deploy on port {port}")
            print("Available tools:", [t.__name__ for t in self.tools])

# Create React agent
agent = LangChainAgent(
    name="react",
    description="React agent that can reason, act, and observe to solve complex tasks"
)

# Simulate a web environment/state
web_state = {
    "current_page": "home",
    "user_logged_in": False,
    "cart_items": [],
    "user_profile": {},
    "search_results": [],
    "notifications": []
}

@agent.tool
def navigate_to_page(page: str) -> str:
    """Navigate to a specific page on the website."""
    valid_pages = ["home", "products", "cart", "profile", "search", "login", "checkout", "orders"]
    if page.lower() in valid_pages:
        web_state["current_page"] = page.lower()
        return f"✅ Navigated to {page} page"
    else:
        return f"❌ Invalid page: {page}. Valid pages: {', '.join(valid_pages)}"

@agent.tool
def search_products(query: str) -> str:
    """Search for products based on query."""
    # Mock product database
    products = [
        {"id": "PROD001", "name": "iPhone 15", "price": 999, "category": "electronics"},
        {"id": "PROD002", "name": "Samsung Galaxy S24", "price": 899, "category": "electronics"},
        {"id": "PROD003", "name": "MacBook Pro", "price": 1999, "category": "computers"},
        {"id": "PROD004", "name": "AirPods Pro", "price": 249, "category": "audio"},
        {"id": "PROD005", "name": "PlayStation 5", "price": 499, "category": "gaming"},
        {"id": "PROD006", "name": "Nike Air Max", "price": 129, "category": "shoes"},
        {"id": "PROD007", "name": "iPad Pro", "price": 799, "category": "tablets"}
    ]
    
    # Simple search logic
    results = [p for p in products if query.lower() in p["name"].lower() or query.lower() in p["category"].lower()]
    web_state["search_results"] = results
    
    if results:
        result_text = f"Found {len(results)} products:\n"
        for prod in results[:3]:  # Show top 3
            result_text += f"  - {prod['name']} (${prod['price']}) [ID: {prod['id']}]\n"
        if len(results) > 3:
            result_text += f"  ... and {len(results) - 3} more"
        return result_text
    else:
        return f"No products found for '{query}'"

@agent.tool
def add_to_cart(product_id: str, quantity: int = 1) -> str:
    """Add a product to the shopping cart."""
    # Mock product database
    products = {
        "PROD001": {"name": "iPhone 15", "price": 999},
        "PROD002": {"name": "Samsung Galaxy S24", "price": 899},
        "PROD003": {"name": "MacBook Pro", "price": 1999},
        "PROD004": {"name": "AirPods Pro", "price": 249},
        "PROD005": {"name": "PlayStation 5", "price": 499},
        "PROD006": {"name": "Nike Air Max", "price": 129},
        "PROD007": {"name": "iPad Pro", "price": 799}
    }
    
    product = products.get(product_id.upper())
    if not product:
        return f"❌ Product with ID {product_id} not found"
    
    # Add to cart
    cart_item = {
        "product_id": product_id.upper(),
        "name": product["name"],
        "price": product["price"],
        "quantity": quantity
    }
    web_state["cart_items"].append(cart_item)
    
    total_items = sum(item["quantity"] for item in web_state["cart_items"])
    return f"✅ Added {quantity}x {product['name']} to cart. Total items in cart: {total_items}"

@agent.tool
def view_cart() -> str:
    """View the current shopping cart contents."""
    if not web_state["cart_items"]:
        return "🛒 Your cart is empty"
    
    total = 0
    cart_text = "🛒 Shopping Cart:\n"
    for item in web_state["cart_items"]:
        item_total = item["price"] * item["quantity"]
        total += item_total
        cart_text += f"  - {item['name']} x{item['quantity']} = ${item_total}\n"
    
    cart_text += f"\n💰 Total: ${total}"
    return cart_text

@agent.tool
def remove_from_cart(product_id: str) -> str:
    """Remove a product from the shopping cart."""
    initial_count = len(web_state["cart_items"])
    web_state["cart_items"] = [
        item for item in web_state["cart_items"] 
        if item["product_id"] != product_id.upper()
    ]
    removed_count = initial_count - len(web_state["cart_items"])
    
    if removed_count > 0:
        return f"✅ Removed {removed_count} item(s) from cart"
    else:
        return f"❌ Product {product_id} not found in cart"

@agent.tool
def login_user(username: str, password: str) -> str:
    """Login user to the system."""
    # Mock user database
    users = {
        "john_doe": {"password": "password123", "email": "john@example.com", "name": "John Doe"},
        "jane_smith": {"password": "mypassword", "email": "jane@example.com", "name": "Jane Smith"},
        "admin": {"password": "admin123", "email": "admin@example.com", "name": "Admin User"}
    }
    
    user = users.get(username.lower())
    if user and user["password"] == password:
        web_state["user_logged_in"] = True
        web_state["user_profile"] = {
            "username": username,
            "email": user["email"],
            "name": user["name"]
        }
        return f"✅ Welcome back, {user['name']}! You are now logged in."
    else:
        return "❌ Invalid username or password"

@agent.tool
def logout_user() -> str:
    """Logout the current user."""
    if web_state["user_logged_in"]:
        username = web_state["user_profile"].get("username", "User")
        web_state["user_logged_in"] = False
        web_state["user_profile"] = {}
        web_state["cart_items"] = []  # Clear cart on logout
        return f"✅ Goodbye, {username}! You have been logged out successfully"
    else:
        return "ℹ️ No user is currently logged in"

@agent.tool
def get_user_profile() -> str:
    """Get current user profile information."""
    if not web_state["user_logged_in"]:
        return "❌ You must be logged in to view profile"
    
    profile = web_state["user_profile"]
    cart_count = len(web_state["cart_items"])
    return f"""👤 User Profile:
  Name: {profile.get('name', 'N/A')}
  Username: {profile.get('username', 'N/A')}
  Email: {profile.get('email', 'N/A')}
  Cart Items: {cart_count}"""

@agent.tool
def get_current_page() -> str:
    """Get information about the current page."""
    return f"📍 Current page: {web_state['current_page']}"

@agent.tool
def get_page_elements() -> str:
    """Get interactive elements available on the current page."""
    page_elements = {
        "home": ["search_bar", "login_button", "products_section", "cart_icon", "featured_products"],
        "products": ["product_list", "search_bar", "filter_options", "sort_by", "category_filter"],
        "cart": ["cart_items", "checkout_button", "remove_item", "update_quantity", "continue_shopping"],
        "profile": ["user_info", "order_history", "logout_button", "edit_profile"],
        "search": ["search_results", "refine_search", "sort_options", "filter_by_price"],
        "login": ["username_field", "password_field", "login_button", "forgot_password", "signup_link"],
        "checkout": ["shipping_info", "payment_info", "place_order_button", "back_to_cart"],
        "orders": ["order_list", "order_details", "track_order", "reorder_button"]
    }
    
    elements = page_elements.get(web_state["current_page"], ["no_specific_elements"])
    return f"🔧 Available elements on {web_state['current_page']} page: {', '.join(elements)}"

@agent.tool
def click_element(element: str) -> str:
    """Click on a UI element."""
    element_actions = {
        "login_button": lambda: "Clicked login button. Please use login_user tool to login.",
        "cart_icon": lambda: navigate_to_page("cart"),
        "checkout_button": lambda: navigate_to_page("checkout"),
        "logout_button": lambda: logout_user(),
        "search_bar": lambda: "Search bar activated. Please use search_products tool to search.",
        "continue_shopping": lambda: navigate_to_page("products"),
        "back_to_cart": lambda: navigate_to_page("cart")
    }
    
    action = element_actions.get(element.lower())
    if action:
        return action()
    else:
        return f"🖱️ Clicked on {element}"

@agent.tool
def fill_form(field: str, value: str) -> str:
    """Fill a form field with a value."""
    return f"📝 Filled {field} with '{value}'"

@agent.tool
def submit_form(form_name: str) -> str:
    """Submit a form."""
    return f"📤 Submitted {form_name} form"

@agent.tool
def get_order_history() -> str:
    """Get user's order history."""
    if not web_state["user_logged_in"]:
        return "❌ You must be logged in to view order history"
    
    # Mock order history
    orders = [
        {"id": "ORD001", "date": "2024-01-15", "total": 1248, "status": "Delivered"},
        {"id": "ORD002", "date": "2024-02-20", "total": 249, "status": "Processing"},
        {"id": "ORD003", "date": "2024-03-10", "total": 999, "status": "Shipped"}
    ]
    
    order_text = "📦 Order History:\n"
    for order in orders:
        order_text += f"  - Order {order['id']} ({order['date']}): ${order['total']} - {order['status']}\n"
    
    return order_text

@agent.tool
def compare_products(product1_id: str, product2_id: str) -> str:
    """Compare two products."""
    products = {
        "PROD001": {"name": "iPhone 15", "price": 999, "category": "electronics", "rating": 4.8},
        "PROD002": {"name": "Samsung Galaxy S24", "price": 899, "category": "electronics", "rating": 4.7},
        "PROD003": {"name": "MacBook Pro", "price": 1999, "category": "computers", "rating": 4.9},
        "PROD004": {"name": "AirPods Pro", "price": 249, "category": "audio", "rating": 4.6}
    }
    
    prod1 = products.get(product1_id.upper())
    prod2 = products.get(product2_id.upper())
    
    if not prod1 or not prod2:
        return "❌ One or both products not found"
    
    comparison = f"""📊 Product Comparison:

{prod1['name']} vs {prod2['name']}

Price: ${prod1['price']} vs ${prod2['price']} ({'Cheaper' if prod1['price'] < prod2['price'] else 'More expensive' if prod1['price'] > prod2['price'] else 'Same price'})
Rating: {prod1['rating']} vs {prod2['rating']} ({'Better' if prod1['rating'] > prod2['rating'] else 'Worse' if prod1['rating'] < prod2['rating'] else 'Same rating'})
Category: {prod1['category']}"""
    
    return comparison

# Setup LLM function
def setup_llm():
    """Setup LLM based on environment variables."""
    llm_provider = os.getenv("LLM_PROVIDER", "openai")
    print(f"Setting up LLM provider: {llm_provider}")
    
    try:
        if llm_provider == "openai":
            from langchain_openai import ChatOpenAI
            api_key = os.getenv("OPENAI_API_KEY")
            if api_key:
                agent.llm = ChatOpenAI(
                    model=os.getenv("LLM_MODEL", "gpt-3.5-turbo"),
                    temperature=float(os.getenv("LLM_TEMPERATURE", "0.7")),
                    api_key=api_key
                )
                print("✅ OpenAI LLM configured")
                return True
            else:
                print("⚠️  OpenAI API key not found")
                
        elif llm_provider == "anthropic":
            from langchain_anthropic import ChatAnthropic
            api_key = os.getenv("ANTHROPIC_API_KEY")
            if api_key:
                agent.llm = ChatAnthropic(
                    model=os.getenv("LLM_MODEL", "claude-3-haiku-20240307"),
                    temperature=float(os.getenv("LLM_TEMPERATURE", "0.7")),
                    anthropic_api_key=api_key
                )
                print("✅ Anthropic LLM configured")
                return True
            else:
                print("⚠️  Anthropic API key not found")
                
        elif llm_provider == "ollama":
            from langchain_community.chat_models import ChatOllama
            agent.llm = ChatOllama(
                model=os.getenv("LLM_MODEL", "llama2"),
                temperature=float(os.getenv("LLM_TEMPERATURE", "0.7"))
            )
            print("✅ Ollama LLM configured")
            return True
            
    except ImportError as e:
        print(f"⚠️  LLM provider {llm_provider} not available: {e}")
    except Exception as e:
        print(f"⚠️  Error setting up LLM: {e}")
    
    return False

# Function to get tool names safely
def get_tool_names(tools):
    """Get tool names safely for different tool types."""
    names = []
    for tool in tools:
        if hasattr(tool, 'name'):
            names.append(tool.name)
        elif hasattr(tool, '__name__'):
            names.append(tool.__name__)
        else:
            names.append(str(tool))
    return names

if __name__ == "__main__":
    print("🚀 Starting React Agent...")
    print("This agent can navigate websites, interact with UI elements, and perform complex tasks.")
    
    # Setup LLM
    llm_setup_success = setup_llm()
    
    print("\n📋 Available tools:")
    tool_names = get_tool_names(agent.tools)
    for name in tool_names:
        print(f"  - {name}")
    
    print("\n🌐 Endpoints available:")
    print("  POST /react/chat")
    print("  GET  /react/tools") 
    print("  POST /react/tools/{tool_name}")
    print("  GET  /react/health")
    
    if not llm_setup_success:
        print("\n⚠️  Warning: LLM not configured. Agent may not function properly.")
        print("Please set LLM_PROVIDER and API keys in environment variables.")
        print("Example:")
        print("  export LLM_PROVIDER=openai")
        print("  export OPENAI_API_KEY=your-api-key")
    
    # Deploy the agent
    try:
        agent.deploy(port=int(os.getenv("PORT", 8005)))
    except Exception as e:
        print(f"❌ Error deploying agent: {e}")
        print("Running in standalone mode...")
        print(f"Agent initialized with {len(agent.tools)} tools")