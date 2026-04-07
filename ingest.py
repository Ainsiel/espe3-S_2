import os
import chromadb
from dotenv import load_dotenv
from llama_index.core import SimpleDirectoryReader, StorageContext, VectorStoreIndex
from llama_index.core.node_parser import SemanticSplitterNodeParser
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.vector_stores.chroma import ChromaVectorStore

load_dotenv()

# Configuración según tutorial
DOCUMENTS_DIR = "./documentos"
CHROMA_DB_DIR = "./chroma_db"
COLLECTION_NAME = "ufro_reglamento"
EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5" # Modelo ligero para CPU [cite: 84]

def main():
    if not os.path.exists(DOCUMENTS_DIR):
        os.makedirs(DOCUMENTS_DIR)
        print(f"Coloca el PDF en {DOCUMENTS_DIR}")
        return

    # 1. Modelo de Embeddings
    embed_model = HuggingFaceEmbedding(model_name=EMBEDDING_MODEL)

    # 2. Cargar PDF
    reader = SimpleDirectoryReader(input_dir=DOCUMENTS_DIR, required_exts=[".pdf"])
    documents = reader.load_data()

    # 3. Semantic Splitting: Agrupa por significado [cite: 91, 92]
    splitter = SemanticSplitterNodeParser(
        buffer_size=1,
        breakpoint_percentile_threshold=95,
        embed_model=embed_model
    )
    nodes = splitter.get_nodes_from_documents(documents)

    # 4. Guardar en ChromaDB [cite: 98, 101]
    db = chromadb.PersistentClient(path=CHROMA_DB_DIR)
    chroma_collection = db.get_or_create_collection(name=COLLECTION_NAME)
    vector_store = ChromaVectorStore(chroma_collection=chroma_collection)
    storage_context = StorageContext.from_defaults(vector_store=vector_store)

    VectorStoreIndex(nodes=nodes, storage_context=storage_context, embed_model=embed_model)
    print(f"Éxito: {len(nodes)} fragmentos indexados en {CHROMA_DB_DIR}")

if __name__ == "__main__":
    main()