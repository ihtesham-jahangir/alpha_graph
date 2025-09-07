"""Core framework implementation with LangChain and LangGraph - Multi-LLM support."""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List, Optional, Union, Sequence
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, BaseMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.tools import tool
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from typing import TypedDict
import uvicorn
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class AgentState(TypedDict):
    """Agent state for LangGraph."""
    messages: Sequence[BaseMessage]

class ChatMessage(BaseModel):
    """Chat message model."""
    message: str
    session_id: Optional[str] = None

# Global FastAPI app instance for uvicorn
app = FastAPI(
    title="LangChain Agent Framework",
    description="A framework for building AI agents with LangChain, LangGraph, and FastAPI - Multi-LLM support",
    version="0.1.0"
)

class LangChainAgent:
    """LangChain-based AI Agent with LangGraph orchestration."""
    
    # Store all agents globally for route registration
    _agents: Dict[str, 'LangChainAgent'] = {}
    
    def __init__(
        self, 
        name: str, 
        description: str,
        llm_model: str = ""
    ):
        self.name = name
        self.description = description
        self.llm_model = llm_model
        self.llm = None  # Will be set by user
        self.tools = []
        self.graph = None
        self.memory = MemorySaver()
        
        # Store instance for global access
        LangChainAgent._agents[name] = self
        
        self.setup_routes()
    
    def tool(self, func):
        """Decorator to register agent tools."""
        tool_func = tool(func)
        self.tools.append(tool_func)
        return tool_func
    
    def setup_routes(self):
        """Setup FastAPI routes for this agent."""
        
        @app.post(f"/{self.name}/chat")
        async def chat(message: ChatMessage):
            return await self.process_message(message.message, message.session_id)
        
        @app.get(f"/{self.name}/tools")
        async def list_tools():
            if not self.tools:
                return {"tools": []}
            return {
                "tools": [
                    {
                        "name": tool.name,
                        "description": tool.description or "No description",
                        "args": tool.args_schema.schema() if hasattr(tool, 'args_schema') and tool.args_schema else {}
                    }
                    for tool in self.tools
                ]
            }
        
        @app.post(f"/{self.name}/tools/{{tool_name}}")
        async def execute_tool(tool_name: str, params: dict):
            if not self.tools:
                raise HTTPException(status_code=400, detail="No tools available")
            
            tool = next((t for t in self.tools if t.name == tool_name), None)
            if not tool:
                raise HTTPException(status_code=404, detail=f"Tool '{tool_name}' not found")
            
            try:
                result = tool.invoke(params)
                return {"result": result}
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))
        
        @app.get(f"/{self.name}/health")
        async def health_check():
            llm_info = "Not configured"
            if self.llm:
                llm_info = f"{self.llm.__class__.__name__}"
                if hasattr(self.llm, 'model_name'):
                    llm_info += f" ({self.llm.model_name})"
                elif hasattr(self.llm, 'model'):
                    llm_info += f" ({self.llm.model})"
            
            return {
                "status": "healthy",
                "agent": self.name,
                "llm": llm_info,
                "tools": [t.name for t in self.tools] if self.tools else []
            }
    
    def build_graph(self):
        """Build the LangGraph workflow with maximum compatibility."""
        if not self.tools:
            raise ValueError("No tools registered. Add tools before building graph.")
        
        if not self.llm:
            raise ValueError("LLM not configured. Set the LLM before building graph.")
        
        # Create agent node with maximum compatibility
        def agent_node(state):
            """Agent node that decides which tools to use."""
            messages = state["messages"]
            
            # Create prompt without placeholder syntax that might not be supported
            tools_info = "\n".join([
                f"{t.name}: {t.description or 'No description'}" 
                for t in self.tools
            ])
            
            # Compatible prompt format
            system_message = f"""You are {self.name}, an AI assistant. You can use the following tools:

{tools_info}

To use a tool, respond with: "Action: tool_name[{{\"param\": \"value\"}}]"
To give a final answer, respond directly with your answer.

Previous conversation:"""
            
            # Create messages manually
            prompt_messages = [SystemMessage(content=system_message)]
            prompt_messages.extend(messages)
            
            try:
                # Try newer method first
                chain = ChatPromptTemplate.from_messages(prompt_messages) | self.llm
                response = chain.invoke({})
            except Exception:
                # Fallback to direct LLM call
                try:
                    # Create a simple conversation format
                    conversation = [
                        SystemMessage(content=system_message)
                    ]
                    conversation.extend(messages)
                    response = self.llm.invoke(conversation)
                except Exception as e:
                    # Ultimate fallback
                    last_message = messages[-1].content if messages else "Hello"
                    response = self.llm.invoke(f"{system_message}\n\nUser: {last_message}")
            
            return {"messages": [response]}
        
        def tool_node(state):
            """Execute tools based on agent's requests."""
            messages = state["messages"]
            last_message = messages[-1]
            
            outputs = []
            
            # Handle tool calls for newer versions
            if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
                for tool_call in last_message.tool_calls:
                    tool = next((t for t in self.tools if t.name == tool_call["name"]), None)
                    if tool:
                        try:
                            result = tool.invoke(tool_call["args"])
                            outputs.append(
                                AIMessage(
                                    content=f"Tool {tool_call['name']} result: {result}",
                                    name=tool_call["name"]
                                )
                            )
                        except Exception as e:
                            outputs.append(
                                AIMessage(
                                    content=f"Tool {tool_call['name']} error: {str(e)}",
                                    name=tool_call["name"]
                                )
                            )
            
            # Handle manual tool calls for older versions
            elif hasattr(last_message, 'content'):
                content = last_message.content
                try:
                    # Parse "Action: tool_name[{"param": "value"}]" format
                    if "Action:" in content:
                        lines = content.split("\n")
                        for line in lines:
                            if line.strip().startswith("Action:"):
                                action_line = line.split("Action:")[1].strip()
                                if "[" in action_line and "]" in action_line:
                                    tool_name_part = action_line.split("[")[0].strip()
                                    args_part = "[" + action_line.split("[", 1)[1]
                                    import json
                                    tool_args = json.loads(args_part.replace("'", "\""))
                                    
                                    tool = next((t for t in self.tools if t.name == tool_name_part), None)
                                    if tool:
                                        result = tool.invoke(tool_args)
                                        outputs.append(
                                            AIMessage(
                                                content=f"Tool {tool_name_part} result: {result}",
                                                name=tool_name_part
                                            )
                                        )
                                        break  # Process only the first action
                except Exception as e:
                    outputs.append(
                        AIMessage(
                            content=f"Error parsing tool call: {str(e)}"
                        )
                    )
            
            return {"messages": outputs}
        
        def should_continue(state):
            """Determine if we should continue or end."""
            messages = state["messages"]
            last_message = messages[-1]
            
            # If the last message has tool calls, continue to tool node
            if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
                return "tools"
            
            # Check for manual tool calls
            if hasattr(last_message, 'content') and "Action:" in last_message.content:
                return "tools"
            
            # Otherwise end
            return "end"
        
        # Build graph with simple structure
        workflow = StateGraph(AgentState)
        workflow.add_node("agent", agent_node)
        workflow.add_node("tools", tool_node)
        
        workflow.set_entry_point("agent")
        workflow.add_conditional_edges(
            "agent",
            should_continue,
            {
                "tools": "tools",
                "end": END
            }
        )
        workflow.add_edge("tools", "agent")
        
        self.graph = workflow.compile(checkpointer=self.memory)
        return self.graph
    
    async def process_message(self, message: str, session_id: str = None) -> Dict[str, Any]:
        """Process user message using LangGraph."""
        try:
            if not self.graph:
                self.build_graph()
            
            # Prepare input
            config = {"configurable": {"thread_id": session_id or "default"}}
            inputs = {"messages": [HumanMessage(content=message)]}
            
            # Run the graph
            result = await self.graph.ainvoke(inputs, config)
            last_message = result["messages"][-1]
            
            return {
                "response": last_message.content,
                "session_id": session_id or "default",
                "tool_calls": getattr(last_message, 'tool_calls', None)
            }
        except Exception as e:
            return {"error": str(e), "response": "Sorry, I encountered an error."}
    
    def deploy(self, host: str = "0.0.0.0", port: int = 8000):
        """Deploy the agent with FastAPI."""
        if not self.tools:
            print("Warning: No tools registered.")
        elif not self.llm:
            print("Warning: LLM not configured. Agent may not function properly.")
        elif not self.graph:
            try:
                self.build_graph()
            except Exception as e:
                print(f"Warning: Could not build graph: {e}")
            
        print(f"🚀 {self.name} deployed!")
        print(f"   URL: http://{host}:{port}")
        print(f"   Docs: http://{host}:{port}/docs")
        if self.tools:
            print(f"   Tools: {[t.name for t in self.tools]}")
        
        # Start uvicorn server
        uvicorn.run("src.core:app", host=host, port=port, reload=False)

# Global routes for framework info
@app.get("/")
async def root():
    return {
        "message": "LangChain Agent Framework - Multi-LLM Support",
        "agents": list(LangChainAgent._agents.keys()),
        "docs": "/docs",
        "usage": "Set LLM_PROVIDER and respective API keys in environment variables"
    }

@app.get("/health")
async def framework_health():
    return {
        "status": "healthy",
        "agents": list(LangChainAgent._agents.keys())
    }

def main():
    """Main entry point."""
    print("LangChain Agent Framework - Multi-LLM Support")
    print("Supported providers: OpenAI, Anthropic, Google, Ollama, Custom")

if __name__ == "__main__":
    main()