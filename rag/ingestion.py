import os
import logging
from dotenv import load_dotenv
from sqlalchemy import make_url

# Standard LlamaIndex v0.12+ imports
from llama_index.core import (
    SimpleDirectoryReader, 
    VectorStoreIndex, 
    StorageContext, 
    Settings
)
from llama_index.core.node_parser import TokenTextSplitter
from llama_index.vector_stores.postgres import PGVectorStore
from llama_index.embeddings.azure_openai import AzureOpenAIEmbedding

# Setup logging to monitor the embedding process
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()

# 1. Configure Azure Embedding Model
# Using text-embedding-3-small for high-performance, cost-effective vectorization
Settings.embed_model = AzureOpenAIEmbedding(
    model="text-embedding-3-small",
    azure_deployment=os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT"),
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
)

# 2. Configure Chunking Strategy
# Breaking documents into 1024-token pieces ensures we don't lose context 
# while staying within the model's window.
Settings.node_parser = TokenTextSplitter(
    chunk_size=1024, 
    chunk_overlap=50
)

def ingest_documents():
    logger.info("📂 1. Reading PDF documents from the ./data folder...")
    
    # Ensure the data directory exists
    if not os.path.exists("./data"):
        os.makedirs("./data")
        logger.warning("Created missing './data' folder. Please place your PDFs there.")
        return

    documents = SimpleDirectoryReader("./data").load_data()
    
    if not documents:
        logger.error("No documents found in ./data. Please add PDFs and try again.")
        return

    logger.info(f"📄 Loaded {len(documents)} pages of unstructured text.")

    # 3. Connect to PostgreSQL pgvector
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        raise ValueError("DATABASE_URL is missing in the .env file!")
    
    url = make_url(db_url)

    # Note: embed_dim=1536 is required for text-embedding-3-small
    vector_store = PGVectorStore.from_params(
        database=url.database,
        host=url.host,
        password=url.password,
        port=url.port,
        user=url.username,
        table_name="financial_document_vectors",
        embed_dim=1536 
    )

    # Attach the vector store to LlamaIndex's storage context
    storage_context = StorageContext.from_defaults(vector_store=vector_store)

    logger.info("🧠 4. Generating embeddings and storing in PostgreSQL...")
    logger.info("⏳ This may take a moment depending on the number of documents...")
    
    # Generate index from documents using the defined storage and chunking settings
    index = VectorStoreIndex.from_documents(
        documents, 
        storage_context=storage_context, 
        show_progress=True
    )
    
    logger.info("✅ Success! Your financial documents are vectorized and stored.")

if __name__ == "__main__":
    ingest_documents()