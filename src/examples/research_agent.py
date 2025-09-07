"""Research agent using LangChain with web search."""

from core import LangChainAgent
import os
from typing import List

agent = LangChainAgent(
    name="ResearchBot",
    description="AI research assistant that can search and analyze information",
    llm_model="gpt-4"
)

@agent.tool
def web_search(query: str) -> str:
    """Search the web for information."""
    # In a real implementation, you'd use Tavily, Google Search, etc.
    # For demo, returning mock results
    mock_results = {
        "python langchain": "LangChain is a framework for developing applications powered by language models.",
        "ai agent frameworks": "Popular frameworks include LangChain, LlamaIndex, and AutoGen.",
        "machine learning": "Machine learning is a subset of AI that enables systems to learn from data."
    }
    
    for key, result in mock_results.items():
        if key in query.lower():
            return result
    
    return f"Found general information about {query}. Would you like me to search more specifically?"

@agent.tool
def analyze_sentiment(text: str) -> str:
    """Analyze sentiment of text."""
    # Mock sentiment analysis
    positive_words = ["good", "great", "excellent", "amazing", "wonderful"]
    negative_words = ["bad", "terrible", "awful", "horrible", "worst"]
    
    text_lower = text.lower()
    pos_count = sum(1 for word in positive_words if word in text_lower)
    neg_count = sum(1 for word in negative_words if word in text_lower)
    
    if pos_count > neg_count:
        return "Positive sentiment detected"
    elif neg_count > pos_count:
        return "Negative sentiment detected"
    else:
        return "Neutral sentiment detected"

@agent.tool
def summarize_text(text: str, max_length: int = 100) -> str:
    """Summarize long text."""
    if len(text) <= max_length:
        return text
    
    # Simple truncation for demo
    return text[:max_length] + "... [truncated]"

if __name__ == "__main__":
    os.environ["OPENAI_API_KEY"] = "your-openai-api-key-here"
    
    print("Starting Research Agent...")
    agent.deploy(port=8003)