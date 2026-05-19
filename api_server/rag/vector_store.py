import json
import os
from pathlib import Path
import chromadb
from chromadb.utils import embedding_functions

# Use the default local embedding function provided by Chroma
# This avoids needing an API key just to create the database
default_ef = embedding_functions.DefaultEmbeddingFunction()

CHROMA_DATA_PATH = "./chroma_db"

def get_chroma_client():
    return chromadb.PersistentClient(path=CHROMA_DATA_PATH)

def get_or_create_collection(client):
    return client.get_or_create_collection(
        name="government_schemes",
        embedding_function=default_ef,
        metadata={"hnsw:space": "cosine"}
    )

def ingest_data(file_path: str):
    print(f"Loading data from {file_path}...")
    
    if not os.path.exists(file_path):
        print(f"Error: File {file_path} not found.")
        return

    with open(file_path, "r", encoding="utf-8") as f:
        schemes = json.load(f)

    client = get_chroma_client()
    collection = get_or_create_collection(client)

    documents = []
    metadatas = []
    ids = []

    for i, scheme in enumerate(schemes):
        title = scheme.get("title", "Unknown Scheme")
        details = scheme.get("details", "")
        benefits = scheme.get("benefits", "")
        eligibility = scheme.get("eligibility", "")
        structured = scheme.get("structured", {})
        
        # Combine text for embedding
        content = f"Scheme: {title}\nDetails: {details}\nBenefits: {benefits}\nEligibility: {eligibility}"
        documents.append(content)
        
        # Store metadata for filtering
        metadata = {
            "title": title,
            "link": scheme.get("link", ""),
            "state": structured.get("state", "all"),
            "gender": structured.get("gender", "all")
        }
        
        # Chroma metadata values must be strings, ints, or floats. Convert lists to comma-separated strings.
        categories = structured.get("category", [])
        if isinstance(categories, list):
            metadata["categories"] = ", ".join(categories)
            
        occupations = structured.get("occupation", [])
        if isinstance(occupations, list):
            metadata["occupations"] = ", ".join(occupations)
            
        income_limit = structured.get("income_limit")
        if income_limit is not None:
            metadata["income_limit_code"] = income_limit
            
        metadatas.append(metadata)
        ids.append(f"scheme_{i}")

    print(f"Ingesting {len(documents)} schemes into ChromaDB...")
    
    # Process in batches to avoid memory issues
    batch_size = 500
    for i in range(0, len(documents), batch_size):
        end = min(i + batch_size, len(documents))
        print(f"Processing batch {i} to {end}...")
        collection.upsert(
            documents=documents[i:end],
            metadatas=metadatas[i:end],
            ids=ids[i:end]
        )
        
    print("Ingestion complete!")

def search_schemes(query: str, n_results: int = 5):
    client = get_chroma_client()
    collection = get_or_create_collection(client)
    
    results = collection.query(
        query_texts=[query],
        n_results=n_results
    )
    
    return results

if __name__ == "__main__":
    # Test the ingestion if run directly
    project_root = Path(__file__).parent.parent.parent
    data_file = project_root / "schemes_structured.json"
    ingest_data(str(data_file))
