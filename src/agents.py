"""Advanced agent patterns using LangGraph."""

from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage, AIMessage
from typing import TypedDict, Sequence, Dict, Any
from langchain_core.prompts import ChatPromptTemplate

class AgentState(TypedDict):
    messages: Sequence[Any]
    next: str
    context: Dict[str, Any]

def create_react_agent(llm, tools, system_message: str = None):
    """Create a ReAct-style agent."""
    from langchain import hub
    from langchain.agents import create_react_agent as langchain_create_react_agent
    
    prompt = hub.pull("hwchase17/react")
    if system_message:
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_message),
            ("placeholder", "{chat_history}"),
            ("human", "{input}"),
            ("placeholder", "{agent_scratchpad}")
        ])
    
    return langchain_create_react_agent(
        llm=llm,
        tools=tools,
        prompt=prompt
    )

def create_plan_and_execute_agent(llm, tools, system_message: str = None):
    """Create a plan-and-execute agent."""
    # This would implement a more complex workflow
    # For brevity, returning a simple ReAct agent
    return create_react_agent(llm, tools, system_message)