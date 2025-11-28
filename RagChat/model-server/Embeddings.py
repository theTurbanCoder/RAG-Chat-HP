from sentence_transformers import SentenceTransformer
from typing import List

class Embeddings:

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):

        self.model_name = model_name
        self.model = None
        self._load_model()

    def _load_model(self):

        try:

            print(f"Loading Embedded Model: {self.model_name}")

            self.model = SentenceTransformer(self.model_name)

            print(
                f"Model Loaded SuccessFully. Embedding Dimenison: {self.model.get_sentence_embedding_dimension()}"
            )

        except Exception as e:

            print(f"Error Printing model {self.model_name}: {e}")
            pass

    def generate_embeddings(self, texts: List[str]):

        if not self.model:
            raise ValueError("Model Not Loaded")
        embeddings = self.model.encode(texts, show_progress_bar=True)
        return embeddings
