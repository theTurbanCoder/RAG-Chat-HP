import VectorStore
import Embeddings
from sentence_transformers import CrossEncoder
from typing import List, Dict, Any
import torch

class RAGRetriever:

    def __init__(self, vector_store: VectorStore, embedding_manager: Embeddings):

        self.vector_store: VectorStore = vector_store
        self.embedding_manager: Embeddings = embedding_manager
        self.reranker_model = CrossEncoder("BAAI/bge-reranker-large", max_length=512)

        pass

    def retrive(
        self,
        query: str,
        top_k: int = 10,
        score_threshold: float = 0.0,
        filter: Dict[str, str] = None,
    ) -> List[Dict[str, Any]]:

        query_embedding = self.embedding_manager.generate_embeddings([query])[0]

        try:

            results = self.vector_store.collection.query(
                query_embeddings=[query_embedding.tolist()], n_results=top_k
            )

            retrieved_docs = []

            if results["documents"] and results["documents"][0]:
                documents = results["documents"][0]
                metadatas = results["metadatas"][0]
                distances = results["distances"][0]
                ids = results["ids"][0]

                for i, (doc_id, document, metadata, distance) in enumerate(
                    zip(ids, documents, metadatas, distances)
                ):

                    similarity_score = 1 - distance

                    if similarity_score >= score_threshold:
                        retrieved_docs.append(
                            {
                                "id": doc_id,
                                "content": document,
                                "metadata": metadata,
                                "similarity_score": similarity_score,
                                "distance": distance,
                                "rank": i + 1,
                            }
                        )

                print(f"Retrieved {len(retrieved_docs)} documents (after filtering)")
            else:
                print("No Documents found")
            return retrieved_docs

        except Exception as e:
            print("No documents found")
            return []
            pass

        pass

    # 2. Add 'self' and proper type hints
    def rerank(
        self, query: str, documents: List[Dict[str, Any]], top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Reranks retrieved documents using a cross-encoder model.
        """

        # Prepare sentence pairs for cross-encoder: [[query, doc1_content], [query, doc2_content], ...]
        sentence_pairs = [[query, doc["content"]] for doc in documents]

        # Get relevance scores using the initialized model
        with torch.no_grad():
            scores = self.reranker_model.predict(sentence_pairs)

        # CRITICAL FIX: Save the score into the document dictionary
        for i, doc in enumerate(documents):
            doc["rerank_score"] = float(scores[i])

        # Sort by the new 'rerank_score' key
        ranked_docs = sorted(documents, key=lambda x: x["rerank_score"], reverse=True)

        return ranked_docs[:top_k]
