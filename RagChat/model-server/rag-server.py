from openai import OpenAI
from flask import Flask, request, jsonify
from Embeddings import Embeddings
from VectorStore import VectorStore
from RAGRetriever import RAGRetriever

embeddings = Embeddings()
vector_store = VectorStore()
rag_retriever = RAGRetriever(vector_store=vector_store, embedding_manager=embeddings)
app = Flask(__name__)
llm_client = OpenAI(base_url="http://localhost:11434/v1", api_key="gemma:7b")


@app.route("/retrieve", methods=["POST"])
def retrieve():
    data = request.json
    query = data.get("query")
    top_k = data.get("top_k", 10)
    results = rag_simple(
        query=query, retriever=rag_retriever, top_k=top_k, llm=llm_client
    )
    data = {"data": results.choices[0].message.content.split("\n")[0]}
    return jsonify(data)


def rag_simple(query, retriever, llm, top_k=5, use_rerank=True):
    print(f"🔎 Searching for: {query}")

    # 1. RETRIEVE: Get 2x candidates to give the Reranker options to choose from
    initial_results = retriever.retrive(query, top_k=top_k * 2)

    if not initial_results:
        return "I couldn't find any information on that in the books."

    # 2. RERANK: Filter down to the best top_k
    if use_rerank:
        final_results = retriever.rerank(query, initial_results, top_k=top_k)
    else:
        final_results = initial_results[:top_k]

    # 3. GENERATE
    context = "\n\n".join([f"[Extract]: {doc['content']}" for doc in final_results])

    messages = [
        {
            "role": "system",
            "content": "You are an expert on the Harry Potter universe. Answer strictly based on the provided book excerpts.",
        },
        {
            "role": "user",
            "content": f"""
    You are an expert on the Harry Potter books.
    Answer the user's question with a concise, single paragraph.
    
    RULES:
    1. Base your answer **STRICTLY AND ONLY** on the context provided below.
    2. If the context does not contain the answer, state: 'The provided excerpts do not contain the answer to this question.'
    
    CONTEXT:
    ---
    {context}
    ---
    
    QUESTION: {query}
    """,
        },
    ]

    # 3. TEMPORARILY RETURN THE RAW CONTEXT (Comment out the real generation step)
    # debug_text = f"--- DEBUG: RETRIEVED CONTEXT ---\n{context}\n\n--- END CONTEXT ---"
    # return create_mock_response(debug_text)

    response = llm.chat.completions.create(
        model="gemma:7b", messages=messages, max_tokens=500, temperature=0.1
    )

    return response


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
