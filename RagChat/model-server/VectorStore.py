from typing import List, Any
import chromadb
from chromadb.config import Settings
from chromadb.utils.batch_utils import create_batches
import os
import uuid
import numpy as np

class VectorStore:

    def __init__(
        self,
        collection_name: str = "harry_potter_clean_v1",
        persist_directory: str = "./knowledge_base/vector_store",
    ):

        self.collection_name = collection_name
        self.persist_directory = persist_directory
        self.client = None
        self.collection = None
        self.initialize_store()

    def initialize_store(self):

        try:
            os.makedirs(self.persist_directory, exist_ok=True)
            self.client = chromadb.PersistentClient(path=self.persist_directory)

            self.collection = self.client.get_or_create_collection(
                name=self.collection_name, metadata={"hnsw:space": "cosine"}
            )  # <--- Add this line)
            print(f"VectorStore Initialized : {self.collection_name}")

        except Exception as e:
            print(f"Error in Vectore Store: {e}")
            raise ValueError("Vector Store Not Created")

    def add_documents(self, documents: List[Any], embeddings: np.ndarray):

        ids = []
        metadatas = []
        documents_text = []
        embeddings_list = []

        for i, (doc, embedding) in enumerate(zip(documents, embeddings)):
            doc_id = f"doc_{uuid.uuid4().hex[:8]}_{i}"
            ids.append(doc_id)

            metadata = dict(doc.metadata)
            metadata["doc_index"] = i
            metadata["content_length"] = len(doc.page_content)
            metadatas.append(metadata)

            documents_text.append(doc.page_content)

            embeddings_list.append(embedding.tolist())

        try:
            # self.collection.add(ids=ids, embeddings=embeddings_list, metadatas=metadatas, documents=documents_text)
            # print(f"Successfully added {len(documents)} documents to the vector store")
            # print(f"Total documents in collection : {self.collection.count()}")
            # pass
            batches = create_batches(
                api=self.collection._client,
                ids=ids,
                embeddings=embeddings_list,
                metadatas=metadatas,
                documents=documents_text,
            )

            for (
                batch_ids,
                batch_embeddings,
                batch_metadatas,
                batch_documents,
            ) in batches:
                self.collection.add(
                    ids=batch_ids,
                    embeddings=batch_embeddings,
                    metadatas=batch_metadatas,
                    documents=batch_documents,
                )

        except Exception as e:
            print(f"Couldnt add data to the Vector Store {e}")
            pass
