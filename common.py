from openai import OpenAI
from qdrant_client import QdrantClient

COLLECTION = "docs"
EMBED_MODEL = "granite-embedding:278m"        # modèle d'embeddings multilingue (bon en français)
EMBED_DIM = 768              # taille des vecteurs de bge-m3
CHAT_MODEL = "llama3.2"    # modèle qui rédige la réponse

# Ollama expose une API compatible OpenAI : on réutilise donc le même SDK.
# La clé est obligatoire pour le SDK mais ignorée par Ollama.
# Pour revenir à OpenAI : OpenAI() + EMBED_MODEL="text-embedding-3-small",
# EMBED_DIM=1536, CHAT_MODEL="gpt-4o-mini" (et supprimer la collection Qdrant !)
openai_client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")

# Qdrant lancé avec Docker
qdrant = QdrantClient(url="http://localhost:6333")


def embed(texts: list[str]) -> list[list[float]]:
    """Transforme une liste de textes en liste de vecteurs (un appel API)."""
    resp = openai_client.embeddings.create(model=EMBED_MODEL, input=texts)
    return [d.embedding for d in resp.data]