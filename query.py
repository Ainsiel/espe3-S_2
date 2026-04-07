import os
import json
import chromadb
from openai import OpenAI
from llama_index.embeddings.huggingface import HuggingFaceEmbedding


class UfroConsultor:
    def __init__(self):
        self.embed_model = HuggingFaceEmbedding(model_name="BAAI/bge-small-en-v1.5")
        self.db = chromadb.PersistentClient(path="./chroma_db")
        self.collection = self.db.get_collection(name="ufro_reglamento")
        self.client = OpenAI(
            api_key=os.getenv("DEEPSEEK_API_KEY"),
            base_url="https://api.deepseek.com"
        )

    def buscar_contexto(self, pregunta, k=5):
        # Convierte pregunta a vector y busca los k más parecidos [cite: 61, 62]
        query_embedding = self.embed_model.get_query_embedding(pregunta)
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=k,
            include=["documents", "metadatas"]
        )

        contexto = ""
        for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
            contexto += f"[Fuente: {meta.get('file_name')}, Pág: {meta.get('page_label')}]\n{doc}\n---\n"
        return contexto

    def preguntar(self, pregunta, sistema_prompt):
        contexto = self.buscar_contexto(pregunta)

        response = self.client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": sistema_prompt},
                {"role": "user", "content": f"CONTEXTO RECUPERADO:\n{contexto}\n\nPREGUNTA: {pregunta}"}
            ],
            temperature=0.1,
            response_format={"type": "json_object"}
        )
        return json.loads(response.choices[0].message.content)