# Démo RAG minimale (Python + Qdrant + OpenAI)

## Installation
    python -m venv .venv
    source .venv/bin/activate        # Windows : .venv\Scripts\activate
    pip install -r requirements.txt
    export OPENAI_API_KEY="sk-..."   # Windows : set OPENAI_API_KEY=sk-...

## Les 3 scénarios
    python generate_pdfs.py                 # crée samples/step1, step2, step3 (une seule fois)

    # Scénario 1 : nouveau document
    python ingest.py samples/step1          # 6 chunks vectorisés
    python ask.py "Quelle est la mise de fonds minimale ?"      # réponse : 5 %

    # Scénario 2 : document mis à jour (1 paragraphe changé)
    python ingest.py samples/step2          # 1 chunk vectorisé, 5 inchangés
    python ask.py "Quelle est la mise de fonds minimale ?"      # réponse : 10 %

    # Scénario 3 : ajout d'un autre PDF
    python ingest.py samples/step3          # politique inchangée, guide_assurance +6 chunks
    python ask.py "Quel est le délai de carence de l'assurance invalidité ?"

## Bonus : suppression
Relance `python ingest.py samples/step1` après le step3 : guide_assurance disparaît de la source,
ses chunks sont supprimés de Qdrant.

## Fichiers
- common.py        : clients OpenAI + Qdrant, fonction embed()
- ingest.py        : parsing, chunking par section, synchronisation incrémentale
- ask.py           : question -> recherche -> LLM -> réponse + sources
- generate_pdfs.py : crée les PDF d'exemple
