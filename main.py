from dotenv import load_dotenv

load_dotenv()
import os

from graph.graph import app

if __name__ == "__main__":
    print("Hello Advanced RAG")
    result = app.invoke(input={"question": "what is agent memory?"})
    print(result["generation"])
