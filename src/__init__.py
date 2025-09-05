# Package initializer for the RAG project
from flask import Flask, request, jsonify
from flask_cors import CORS

from .config import CONFIG
from .data_ingest import ingest_all
from .vector_db import EmbeddingStore
from .rag_pipeline import RAGPipeline


def create_app() -> Flask:
    app = Flask(__name__)
    CORS(app)
    
    # Auto-build index on startup
    try:
        pipeline = RAGPipeline()
        print("✅ RAG Pipeline initialized successfully")
    except Exception as e:
        print(f"⚠️ Warning: Could not initialize RAG Pipeline: {e}")

    @app.get("/health")
    def health():
        return jsonify({"status": "ok"})

    @app.post("/api/index")
    def api_index():
        chunks = ingest_all()
        store = EmbeddingStore()
        store.add_chunks(chunks)
        return jsonify({"message": "Index built", "chunks": len(chunks)})

    @app.post("/api/ask")
    def api_ask():
        data = request.get_json(silent=True) or {}
        query = (data.get("query") or "").strip()
        if not query:
            return jsonify({"error": "Missing query"}), 400
        pipeline = RAGPipeline()
        result = pipeline.generate(query)
        return jsonify(result)

    @app.post("/api/conversation")
    def api_conversation():
        data = request.get_json(silent=True) or {}
        code = data.get("code", "").strip()
        question = data.get("question", "").strip()
        
        if not code or not question:
            return jsonify({"error": "Missing code or question"}), 400
            
        pipeline = RAGPipeline()
        result = pipeline.conversational_analysis(code, question)
        return jsonify(result)

    return app


app = create_app()
