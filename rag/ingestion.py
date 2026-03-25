import os
from dotenv import load_dotenv
from sqlalchemy import make_url
from llama_index.core import SimpleDirectoryReader, VectorStoreIndex, StorageContext, Settings
from llama_index.vector_stores.postgres import PGVectorStore
from llama_index.embeddings.azure_openai import AzureOpenAIEmbedding

# Load the environment variables from your .env file
load_dotenv()

# Configure LlamaIndex to use your Azure Embedding model
Settings.embed_model = AzureOpenAIEmbedding(
    model="text-embedding-3-small",
    azure_deployment=os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT"),
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
)

def ingest_documents():
    print("📂 1. Reading PDF documents from the data/ folder...")
    # This reads every PDF inside your data/ folder
    documents = SimpleDirectoryReader("./data").load_data()
    print(f"📄 Loaded {len(documents)} pages of unstructured text.")
                                        
    print("🔌 2. Connecting to PostgreSQL pgvector...")
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        raise ValueError("DATABASE_URL is missing in the .env file!")
    url = make_url(db_url)

    # Set up the connection to our vector table
    vector_store = PGVectorStore.from_params(
        database=url.database,
        host=url.host,
        password=url.password,
        port=url.port,
        user=url.username,
        table_name="financial_document_vectors",
        embed_dim=1536  # Standard dimension for text-embedding-3-small
    )

    # Attach the vector store to LlamaIndex's storage context
    storage_context = StorageContext.from_defaults(vector_store=vector_store)

    print("🧠 3. Generating embeddings using Azure and storing them in the database...")
    print("⏳ (This might take a minute as it talks to the Azure API...)")
    
    # This chunks the text, creates embeddings via the API, and saves to PostgreSQL
    index = VectorStoreIndex.from_documents(
        documents, 
        storage_context=storage_context, 
        show_progress=True
    )
    
    print("✅ Success! The unstructured document is now vectorized and stored in PostgreSQL.")

if __name__ == "__main__":
    ingest_documents()