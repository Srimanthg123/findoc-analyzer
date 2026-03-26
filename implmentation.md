🚀 FinDoc Analyzer  : Implementation Documentation
1. Project Overview : 

=====>> FinDoc Analyzer is a production-grade Agentic RAG (Retrieval-Augmented Generation) system. It leverages a ReAct Agent to intelligently navigate between structured SQL data, unstructured PDF text, and real-time market APIs to provide comprehensive financial insights.


2. System Architecture

        The system is built on a modular "Guardrailed-RAG" stack:

       1. Orchestration: LlamaIndex (v0.12.x)
       2. LLM & Embeddings: Azure OpenAI (gpt-4o-mini & text-embedding-3-small)
       3. Database: PostgreSQL with pgvector for hybrid storage
       4. Observability: Langfuse
====>API Framework: FastAPI

3. The Agentic Flow  ===>
      1. The ReActAgent follows a "Thought-Action-Observation" loop to answer complex queries.

      2  Input: User asks a multi-part financial question.

      3  Thought: Agent decides which tool is needed (SQL for exact numbers, Vector for "why" reasons).

      4  Action: Executes the tool (e.g., sql_financial_data).

      5  Observation: Receives the raw data (e.g., "Revenue grew 23%").

      Final Answer: Formats the answer in English, validated by the FinancialSafetySystem.


4. Implementation Details
    A. Data Ingestion (rag/ingestion.py)
Chunking Strategy: TokenTextSplitter with chunk_size=1024 and overlap=50.

Vectorization: Documents from the ./data folder are converted into 1536-dimension vectors and stored in financial_document_vectors.

    B. Intelligent Retriever (rag/retriever.py)
SQL Tool: NLSQLTableQueryEngine for querying financial_statements and quarterly_revenue_breakdown.

Vector Tool: VectorStoreIndex for qualitative analysis of the TechVision Annual Report 2024.

MCP Tool: FunctionTool for real-time ticker data.

System Lock: A strict context prompt forces the agent to remain in English.
    C. Safety Guardrails (rag/safety.py)
Language Filter: Heuristic check for non-English markers (e.g., "est", "dans").

Topic Control: Blocks off-topic queries (Medical, Sports, etc.).

PII Masking: Regex patterns to mask 16-digit sensitive numbers.