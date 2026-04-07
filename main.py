import os
from dotenv import load_dotenv
from query import UfroConsultor

load_dotenv()


def cargar_contrato():
    with open("contrato.md", "r", encoding="utf-8") as f:
        return f.read()


def main():
    if not os.path.exists("./chroma_db"):
        print("Error: Base de datos no encontrada. Ejecuta 'python ingest.py' primero.")
        return

    consultor = UfroConsultor()
    sistema_prompt = cargar_contrato()

    print("\n--- AUDITOR UFRO RAG ACTIVO ---")

    while True:
        user_input = input("\nConsulta Estudiante > ").strip()
        if user_input.lower() in ["salir", "exit"]: break
        if not user_input: continue

        print("Buscando en la normativa...", end="\r")
        try:
            res = consultor.preguntar(user_input, sistema_prompt)
            import json
            print("\n" + "=" * 60)
            print(json.dumps(res, indent=4, ensure_ascii=False))
            print("=" * 60)
        except Exception as e:
            print(f"\nError: {e}")


if __name__ == "__main__":
    main()