"""Ingestion incrémentale d'un dossier de PDF dans Qdrant.

Usage : python ingest.py samples/step1

Idée : le dossier est l'état COMPLET de la source. À chaque exécution on compare
avec ce qui est déjà dans Qdrant et on ne fait que le minimum :
  - section nouvelle ou modifiée -> on calcule l'embedding et on l'enregistre
  - section inchangée            -> on ne fait rien (zéro coût d'embedding)
  - section disparue             -> on la supprime
  - document disparu du dossier  -> on supprime tous ses chunks
"""
import hashlib
import re
import sys
import uuid
from pathlib import Path

from pypdf import PdfReader
from qdrant_client import models

from common import COLLECTION, EMBED_DIM, embed, qdrant

CHAPITRE_RE = re.compile(r"^Chapitre (\d+)\s*:\s*(.+)$")
SECTION_RE = re.compile(r"^Section (\d+\.\d+)\s*:\s*(.+)$")


# ---------- 1. PARSING + CHUNKING ----------
def parse_pdf(path: Path):
    """Lit le PDF et retourne (titre, sections). 1 chunk = 1 section."""
    reader = PdfReader(path)
    titre = None
    chapitre = None
    courante = None
    sections = []

    for num_page, page in enumerate(reader.pages, start=1):
        for ligne in page.extract_text().splitlines():
            ligne = ligne.strip()
            if not ligne:
                continue
            if titre is None:  # la 1re ligne du PDF est le titre du document
                titre = ligne
            elif m := CHAPITRE_RE.match(ligne):
                chapitre = f"Chapitre {m[1]} : {m[2]}"
                courante = None
            elif m := SECTION_RE.match(ligne):
                courante = {
                    "cle": m[1],  # ex. "1.2"
                    "section": f"Section {m[1]} : {m[2]}",
                    "chapitre": chapitre,
                    "page": num_page,
                    "lignes": [],
                }
                sections.append(courante)
            elif courante is not None:
                courante["lignes"].append(ligne)
    return titre, sections


def build_chunks(path: Path) -> dict:
    """Retourne {id_du_point: {"texte", "payload"}} pour un PDF."""
    doc_id = path.stem  # identifiant stable du document (ici : nom du fichier)
    titre, sections = parse_pdf(path)
    chunks = {}
    for s in sections:
        corps = " ".join(s["lignes"])
        # On préfixe le texte avec son "fil d'Ariane" : ça aide beaucoup la recherche.
        texte = f"{titre} > {s['chapitre']} > {s['section']}\n{corps}"
        # ID stable : même document + même section = même ID, donc un upsert écrase l'ancien.
        point_id = str(uuid.uuid5(uuid.NAMESPACE_URL, f"{doc_id}:{s['cle']}"))
        chunks[point_id] = {
            "texte": texte,
            "payload": {
                "text": texte,
                "doc_id": doc_id,
                "title": titre,
                "chapter": s["chapitre"],
                "section": s["section"],
                "page": s["page"],
                "source": path.name,  # plus tard : l'URL SharePoint / Confluence
                "content_hash": hashlib.sha256(texte.encode()).hexdigest(),
            },
        }
    return chunks


# ---------- 2. SYNCHRONISATION AVEC QDRANT ----------
def chunks_existants(doc_id: str) -> dict:
    """Retourne {id: content_hash} des chunks déjà stockés pour ce document."""
    filtre = models.Filter(
        must=[models.FieldCondition(key="doc_id", match=models.MatchValue(value=doc_id))]
    )
    points, _ = qdrant.scroll(
        COLLECTION, scroll_filter=filtre, limit=10_000, with_payload=["content_hash"]
    )
    return {str(p.id): p.payload["content_hash"] for p in points}


def sync_document(path: Path):
    nouveaux = build_chunks(path)
    existants = chunks_existants(path.stem)

    a_embedder = [
        pid for pid, c in nouveaux.items()
        if existants.get(pid) != c["payload"]["content_hash"]
    ]
    a_supprimer = [pid for pid in existants if pid not in nouveaux]

    if a_embedder:
        vecteurs = embed([nouveaux[pid]["texte"] for pid in a_embedder])
        qdrant.upsert(
            COLLECTION,
            points=[
                models.PointStruct(id=pid, vector=v, payload=nouveaux[pid]["payload"])
                for pid, v in zip(a_embedder, vecteurs)
            ],
        )
    if a_supprimer:
        qdrant.delete(COLLECTION, points_selector=models.PointIdsList(points=a_supprimer))

    inchanges = len(nouveaux) - len(a_embedder)
    print(
        f"{path.name}: {len(a_embedder)} chunk(s) vectorisé(s), "
        f"{inchanges} inchangé(s), {len(a_supprimer)} supprimé(s)"
    )


def supprimer_documents_disparus(doc_ids_presents: set):
    points, _ = qdrant.scroll(COLLECTION, limit=10_000, with_payload=["doc_id"])
    en_base = {p.payload["doc_id"] for p in points}
    for doc_id in en_base - doc_ids_presents:
        filtre = models.Filter(
            must=[models.FieldCondition(key="doc_id", match=models.MatchValue(value=doc_id))]
        )
        qdrant.delete(COLLECTION, points_selector=models.FilterSelector(filter=filtre))
        print(f"{doc_id}: document disparu de la source -> chunks supprimés")


def main(dossier: str):
    if not qdrant.collection_exists(COLLECTION):
        qdrant.create_collection(
            COLLECTION,
            vectors_config=models.VectorParams(size=EMBED_DIM, distance=models.Distance.COSINE),
        )
    pdfs = sorted(Path(dossier).glob("*.pdf"))
    for pdf in pdfs:
        sync_document(pdf)
    supprimer_documents_disparus({p.stem for p in pdfs})
    print("Total de points dans Qdrant :", qdrant.count(COLLECTION).count)


if __name__ == "__main__":
    main(sys.argv[1])
