import os
import logging
from dotenv import load_dotenv
from sqlalchemy import create_engine, make_url

from llama_index.core import SQLDatabase, VectorStoreIndex, Settings
from llama_index.core.query_engine import NLSQLTableQueryEngine
from llama_index.core.tools import QueryEngineTool, FunctionTool
# Use the explicit path to resolve Pydantic-related AttributeError during initialization
from llama_index.core.agent.react.base import ReActAgent 
from llama_index.core.callbacks import CallbackManager
from llama_index.vector_stores.postgres import PGVectorStore
from llama_index.llms.azure_openai import AzureOpenAI
from llama_index.embeddings.azure_openai import AzureOpenAIEmbedding

# Import Langfuse LlamaIndex Handler for observability 
from langfuse.llama_index import LlamaIndexCallbackHandler

# Import your MCP client for external tool integration 
from .mcp_client import mcp_client

logger = logging.getLogger(__name__)
load_dotenv()

# 1. Initialize Azure Models 
Settings.llm = AzureOpenAI(
    azure_deployment=os.getenv("AZURE_OPENAI_LLM_DEPLOYMENT"),
    model="gpt-4o-mini",
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
)

Settings.embed_model = AzureOpenAIEmbedding(
    azure_deployment=os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT"),
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
)

# 2. Wire up Langfuse Observability
langfuse_callback_handler = LlamaIndexCallbackHandler(
    public_key=os.getenv("LANGFUSE_PUBLIC_KEY"),
    secret_key=os.getenv("LANGFUSE_SECRET_KEY"),
    host=os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com")
)
Settings.callback_manager = CallbackManager([langfuse_callback_handler])

# 3. Set up Database Connections
db_url = os.getenv("DATABASE_URL")
if not db_url:
    raise ValueError("DATABASE_URL is missing in the .env file!")
    
url = make_url(db_url)
engine = create_engine(db_url)

def get_financial_agent():
    logger.info("Initializing the Intelligent Financial Agent...")
    
    # --- Tool 1: SQL QUERY ENGINE ---
    sql_database = SQLDatabase(engine)
    sql_query_engine = NLSQLTableQueryEngine(sql_database=sql_database) 
    
    sql_tool = QueryEngineTool.from_defaults(
        query_engine=sql_query_engine,
        name="sql_financial_data",
        description=(
            "Translates natural language to SQL. "
            "Use this tool for exact numbers, historical revenue, profit margins, "
            "financial ratios, or year-over-year comparisons from structured tables."
        ),
    )

    # --- Tool 2: VECTOR QUERY ENGINE ---
    vector_store = PGVectorStore.from_params(
        database=url.database, host=url.host, password=url.password,
        port=url.port, user=url.username, table_name="financial_document_vectors", 
        embed_dim=1536
    )
    vector_index = VectorStoreIndex.from_vector_store(vector_store=vector_store)
    vector_query_engine = vector_index.as_query_engine()
    
    vector_tool = QueryEngineTool.from_defaults(
        query_engine=vector_query_engine,
        name="vector_annual_report",
        description=(
            "Use this tool to answer questions about management discussions, "
            "strategic plans, detailed risk descriptions, and qualitative summaries."
        ),
    )

    # --- Tool 3: MCP EXTERNAL API ---
    mcp_tool = FunctionTool.from_defaults(
        fn=mcp_client.fetch_real_time_stock,
        name="mcp_stock_fetcher",
        description=(
            "Use this tool to fetch real-time live stock prices and daily changes "
            "for specific stock tickers (e.g., TECHV, MSFT)."
        ),
    )

    # --- THE AGENT SETTINGS ---
    # This system prompt prevents the agent from switching to French/other languages.
    system_context = (
        "You are a professional Financial AI Assistant for FinDoc Analyzer. "
        "Your goal is to provide accurate financial insights using SQL, Vector Search, and Real-time data. "
        "CRITICAL: You must ALWAYS respond in English. Do not use French or any other language. "
        "Be precise with numbers and always cite the specific tool you used to get the data."
    )

    # Instantiate ReActAgent with the context (System Prompt)
    agent = ReActAgent.from_tools(
        tools=[sql_tool, vector_tool, mcp_tool],
        llm=Settings.llm,
        verbose=True,
        context=system_context
    )
    
    return agent

# Export the agent instance for use in main.py
financial_query_engine = get_financial_agent()