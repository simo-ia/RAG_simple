from openai import OpenAI
from qdrant_client import QdrantClient

COLLECTION = "docs"
EMBED_MODEL = "text-embedding-3-small"
EMBED_DIM = 1536  # taille des vecteurs de ce modèle
CHAT_MODEL = "gpt-4o-mini"

openai_client = OpenAI()  # lit la variable d'environnement OPENAI_API_KEY

# Mode local : Qdrant stocke tout dans un dossier, pas besoin de Docker pour débuter.
# Plus tard, avec Docker : QdrantClient(url="http://localhost:6333")
qdrant = QdrantClient(path="./qdrant_data")


def embed(texts: list[str]) -> list[list[float]]:
    """Transforme une liste de textes en liste de vecteurs (un appel API)."""
    resp = openai_client.embeddings.create(model=EMBED_MODEL, input=texts)
    return [d.embedding for d in resp.data]
