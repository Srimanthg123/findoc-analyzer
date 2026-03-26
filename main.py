from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import logging

# Import the fixed agent and safety modules from your local folders
from rag.retriever import financial_query_engine
from rag.safety import safety_system

# Set up logging to monitor what the app is doing behind the scenes
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize the FastAPI application
app = FastAPI(
    title="FinDoc Analyzer API",
    description="Production-grade RAG system for intelligent financial document analysis.",
    version="1.0.0"
)

# Define what the API expects to receive from the user
class QueryRequest(BaseModel):
    question: str

# Define what the API will send back to the user
class QueryResponse(BaseModel):
    answer: str
    requires_human_handoff: bool

@app.post("/api/analyze", response_model=QueryResponse)
async def analyze_financial_query(request: QueryRequest):
    try:
        user_query = request.question.strip()
        
        # 1. Input Guardrail: Reject empty or extremely short queries
        if len(user_query) < 5:
            raise HTTPException(status_code=400, detail="Query is too short.")

        logger.info(f"Processing query: {user_query}")
        
        # 2. Execute the Query via the ReActAgent
        # FIXED: Changed .query() to .chat() because the engine is a ReActAgent.
        # This allows the agent to 'think' and pick between SQL, Vector, or MCP tools.
        raw_response = financial_query_engine.chat(user_query)
        response_text = str(raw_response)
        
        # 3. Pass the generated answer through Safety Guardrails & Handoff checks
        safety_check = safety_system.validate_response(user_query, response_text)
        
        # 4. Return the final audited response
        return QueryResponse(
            answer=safety_check["safe_response"],
            requires_human_handoff=safety_check["requires_handoff"]
        )

    except Exception as e:
        logger.error(f"Error processing query: {str(e)}")
        # Providing the internal error detail helps in debugging during development
        raise HTTPException(
            status_code=500, 
            detail=f"Internal processing error: {str(e)}"
        )

# A simple endpoint to verify the server is running
@app.get("/health")
async def health_check():
    return {"status": "healthy", "system": "FinDoc Analyzer"}