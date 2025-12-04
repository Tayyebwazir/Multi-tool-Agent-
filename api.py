"""
FastAPI Application for AI Agent
RESTful API endpoints for the intelligent agent system
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from agent import AIAgent
import uvicorn


# Initialize FastAPI app
app = FastAPI(
    title="AI Agent API",
    description="Intelligent multi-tool agent for GlobalMart customer service",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize agent
agent = None


# Pydantic models for request/response
class QueryRequest(BaseModel):
    query: str
    include_routing: Optional[bool] = False


class ToolResult(BaseModel):
    tool: str
    reasoning: str
    result: str


class QueryResponse(BaseModel):
    query: str
    final_answer: str
    routing: Optional[Dict[str, Any]] = None
    tool_results: Optional[List[Dict[str, str]]] = None


class HealthResponse(BaseModel):
    status: str
    message: str


class ToolInfo(BaseModel):
    name: str
    description: str


class ToolsResponse(BaseModel):
    tools: List[ToolInfo]


@app.on_event("startup")
async def startup_event():
    """Initialize the agent on startup"""
    global agent
    try:
        agent = AIAgent()
        print("✓ AI Agent initialized successfully")
    except Exception as e:
        print(f"✗ Failed to initialize agent: {e}")
        raise


@app.get("/", response_model=HealthResponse)
async def root():
    """Root endpoint"""
    return {
        "status": "online",
        "message": "AI Agent API is running. Use /docs for API documentation."
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    if agent is None:
        raise HTTPException(status_code=503, detail="Agent not initialized")
    
    return {
        "status": "healthy",
        "message": "All systems operational"
    }


@app.get("/tools", response_model=ToolsResponse)
async def get_tools():
    """Get information about available tools"""
    if agent is None:
        raise HTTPException(status_code=503, detail="Agent not initialized")
    
    tools_info = [
        {
            "name": tool_data["name"],
            "description": tool_data["description"]
        }
        for tool_data in agent.tools.values()
    ]
    
    return {"tools": tools_info}


@app.post("/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """
    Process a user query using the AI agent
    
    Args:
        request: QueryRequest with user's question
        
    Returns:
        QueryResponse with answer and optional routing information
    """
    if agent is None:
        raise HTTPException(status_code=503, detail="Agent not initialized")
    
    if not request.query or not request.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    
    try:
        # Process the query
        result = agent.process_query(request.query)
        
        # Prepare response
        response = {
            "query": result["query"],
            "final_answer": result["final_answer"]
        }
        
        # Include routing info if requested
        if request.include_routing:
            response["routing"] = result["routing"]
            response["tool_results"] = result["tool_results"]
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")


@app.post("/query/detailed", response_model=QueryResponse)
async def process_query_detailed(request: QueryRequest):
    """
    Process a user query with detailed routing information
    
    Args:
        request: QueryRequest with user's question
        
    Returns:
        QueryResponse with full details including routing and tool results
    """
    request.include_routing = True
    return await process_query(request)


# Tool-specific endpoints
@app.post("/tools/rag")
async def query_rag(request: QueryRequest):
    """Query only the GlobalMart RAG tool"""
    if agent is None:
        raise HTTPException(status_code=503, detail="Agent not initialized")
    
    try:
        result = agent.rag_tool.query(request.query)
        return {"query": request.query, "result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/tools/calculator")
async def query_calculator(request: QueryRequest):
    """Query only the Calculator tool"""
    if agent is None:
        raise HTTPException(status_code=503, detail="Agent not initialized")
    
    try:
        result = agent.calc_tool.query(request.query)
        return {"query": request.query, "result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/tools/wikipedia")
async def query_wikipedia(request: QueryRequest):
    """Query only the Wikipedia tool"""
    if agent is None:
        raise HTTPException(status_code=503, detail="Agent not initialized")
    
    try:
        result = agent.wiki_tool.query(request.query)
        return {"query": request.query, "result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run(
        "api:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
