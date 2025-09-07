"""Customer support agent using LangChain."""

from core import LangChainAgent
import os

agent = LangChainAgent(
    name="SupportBot",
    description="Customer support assistant with knowledge base",
    llm_model="gpt-3.5-turbo"
)   

@agent.tool
def handle_refund(ticket_id: str) -> str:
    """Process refund requests."""
    refunds = {
        "TICKET001": "approved",
        "TICKET002": "pending",
        "TICKET003": "rejected"
    }
    
    status = refunds.get(ticket_id.upper(), "not found")
    if status == "approved":
        return f"✅ Refund ticket {ticket_id} has been approved. Processing will take 3-5 business days."
    elif status == "pending":
        return f"⏳ Refund ticket {ticket_id} is currently being reviewed. Please check back in 24 hours."
    elif status == "rejected":
        return f"❌ Refund ticket {ticket_id} has been rejected. Please contact support for more information."
    else:
        return f"❓ Refund ticket {ticket_id} not found. Please verify the ticket ID."

@agent.tool
def escalate_issue(issue_type: str, priority: str = "medium") -> str:
    """Escalate complex issues to human agents."""
    return f"🚨 Your {issue_type} issue has been escalated with {priority} priority. A specialist will contact you within 24 hours."

@agent.tool
def search_knowledge_base(query: str) -> str:
    """Search knowledge base for answers."""
    knowledge_base = {
        "return policy": "You can return items within 30 days of purchase with original packaging.",
        "shipping": "Free shipping on orders over $50. Standard delivery in 3-5 business days.",
        "warranty": "All products come with 1-year manufacturer warranty."
    }
    
    # Simple keyword matching
    for key, value in knowledge_base.items():
        if key in query.lower():
            return value
    
    return "I couldn't find specific information about that. Let me escalate this to a human agent."

if __name__ == "__main__":
    os.environ["OPENAI_API_KEY"] = "your-openai-api-key-here"
    
    print("Starting Customer Support Agent...")
    agent.deploy(port=8002)