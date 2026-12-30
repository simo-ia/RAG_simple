"""Petit jeu de tests pour mesurer la qualité du RAG.

À lancer APRÈS `python ingest.py samples/step3` (état final : politique v2 + guide).
Usage : python eval.py

Pour chaque question on vérifie 2 choses, séparément :
  1. RETRIEVAL : la bonne section est-elle dans les chunks retournés par Qdrant ?
  2. RÉPONSE   : la réponse du LLM contient-elle le fait attendu ?
"""
from ask import answer, retrieve

# (question, doc_id attendu, début du nom de section attendu, mot-clé attendu dans la réponse)
TESTS = [
    ("Quelle est la mise de fonds minimale pour une résidence principale ?",
     "politique_credit", "Section 1.2", "10"),
    ("Quel est le ratio d'amortissement brut maximal de la dette ?",
     "politique_credit", "Section 1.3", "39"),
    ("Qui peut approuver un prêt hypothécaire de 700 000 $ ?",
     "politique_credit", "Section 2.2", "directeur"),
    ("Combien de temps une approbation de prêt reste-t-elle valide ?",
     "politique_credit", "Section 2.3", "120"),
    ("Quel est le délai de carence de l'assurance invalidité ?",
     "guide_assurance", "Section 1.2", "60"),
    ("Quel est le montant maximal de l'assurance maladies graves ?",
     "guide_assurance", "Section 1.3", "250"),
    ("Quel document faut-il fournir en cas de décès de l'emprunteur ?",
     "guide_assurance", "Section 2.2", "certificat"),
    ("Dans combien de jours faut-il déclarer un sinistre ?",
     "guide_assurance", "Section 2.1", "30"),
]


def main():
    retrieval_ok = 0
    reponse_ok = 0

    for question, doc_attendu, section_attendue, mot_cle in TESTS:
        hits = retrieve(question)

        # Rang du bon chunk dans les résultats (1 = premier), ou None s'il est absent
        rang = None
        for i, h in enumerate(hits, start=1):
            if h.payload["doc_id"] == doc_attendu and h.payload["section"].startswith(section_attendue):
                rang = i
                break

        texte = answer(question, hits)
        r_ok = rang is not None
        a_ok = mot_cle.lower() in texte.lower()
        retrieval_ok += r_ok
        reponse_ok += a_ok

        print(f"\nQ: {question}")
        print(f"   retrieval : {'OK, rang ' + str(rang) if r_ok else 'RATÉ (bon chunk absent)'}")
        print(f"   réponse   : {'OK' if a_ok else 'À VÉRIFIER'} (mot-clé attendu : {mot_cle!r})")
        print(f"   -> {texte[:150].replace(chr(10), ' ')}")

    n = len(TESTS)
    print(f"\nRésultat : retrieval {retrieval_ok}/{n}, réponses {reponse_ok}/{n}")


if __name__ == "__main__":
    main()