"""Pose une question au chatbot.

Usage : python ask.py "Quelle est la mise de fonds minimale ?"
"""
import sys

from common import CHAT_MODEL, COLLECTION, embed, openai_client, qdrant

SYSTEM = (
    "Tu es un assistant interne d'une banque. Réponds en français, uniquement à partir "
    "des extraits fournis. Cite les extraits utilisés par leur numéro, par exemple [1]. "
    "Si les extraits ne contiennent pas la réponse, dis que tu ne sais pas."
)


def retrieve(question: str, limit: int = 4):
    """ÉTAPE RETRIEVAL : retourne les `limit` chunks les plus proches de la question."""
    vecteur = embed([question])[0]  # même modèle que pour l'ingestion !
    return qdrant.query_points(COLLECTION, query=vecteur, limit=limit, with_payload=True).points


def answer(question: str, hits) -> str:
    """ÉTAPE GÉNÉRATION : le LLM répond à partir des extraits numérotés."""
    contexte = "\n\n".join(f"[{i}] {h.payload['text']}" for i, h in enumerate(hits, start=1))
    resp = openai_client.chat.completions.create(
        model=CHAT_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"Extraits :\n{contexte}\n\nQuestion : {question}"},
        ],
    )
    return resp.choices[0].message.content


def print_sources(hits):
    # Les sources viennent des métadonnées (jamais écrites par le LLM)
    print("\nSources consultées :")
    for i, h in enumerate(hits, start=1):
        p = h.payload
        print(f"  [{i}] {p['source']} | {p['chapter']} > {p['section']} | page {p['page']} | score {h.score:.2f}")


if __name__ == "__main__":
    question = sys.argv[1]
    hits = retrieve(question)
    print(answer(question, hits))
    print_sources(hits)