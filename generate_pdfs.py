"""Génère les PDF d'exemple (contenu fictif) dans samples/step1, step2, step3.

step1 : politique_credit.pdf (version 1)
step2 : politique_credit.pdf (version 2 : UN seul paragraphe modifié)
step3 : politique_credit.pdf (version 2) + guide_assurance.pdf (nouveau document)

Chaque dossier "stepN" représente l'état complet de la source à un moment donné.
"""
import copy
from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer

# Un document = (titre, [chapitres])
# Un chapitre = (titre, [sections])
# Une section = (titre, [5 paragraphes])
POLITIQUE_CREDIT = (
    "Politique de crédit hypothécaire",
    [
        ("Admissibilité", [
            ("Conditions générales", [
                "Tout demandeur doit être âgé d'au moins 18 ans et résider au Canada.",
                "Le demandeur doit détenir un emploi stable depuis au moins deux ans ou démontrer un revenu équivalent.",
                "Les travailleurs autonomes doivent fournir leurs deux derniers avis de cotisation.",
                "Le dossier de crédit du demandeur est consulté auprès d'une agence de crédit avec son consentement.",
                "Une cote de crédit minimale de 650 est exigée pour les produits hypothécaires standards.",
            ]),
            ("Mise de fonds", [
                "La mise de fonds provient des épargnes personnelles du demandeur ou d'un don familial documenté.",
                "La mise de fonds minimale est de 5 % du prix d'achat pour une résidence principale.",
                "Pour une propriété destinée à la location, la mise de fonds minimale est de 20 %.",
                "Un prêt dont la mise de fonds est inférieure à 20 % exige une assurance prêt hypothécaire.",
                "L'origine des fonds doit être vérifiée au moyen des relevés bancaires des 90 derniers jours.",
            ]),
            ("Ratios d'endettement", [
                "Le ratio d'amortissement brut de la dette ne doit pas dépasser 39 % du revenu brut.",
                "Le ratio d'amortissement total de la dette ne doit pas dépasser 44 % du revenu brut.",
                "Le calcul inclut le capital, les intérêts, les taxes foncières et les frais de chauffage.",
                "Les pensions alimentaires et les prêts automobiles sont comptés dans les obligations du demandeur.",
                "Le taux utilisé pour le calcul est le taux contractuel majoré de 2 points de pourcentage.",
            ]),
        ]),
        ("Exceptions et approbation", [
            ("Dérogations", [
                "Une dérogation est une exception approuvée à une règle de la présente politique.",
                "Toute demande de dérogation doit être justifiée par écrit par le conseiller responsable du dossier.",
                "Les dérogations aux ratios d'endettement sont limitées à 2 points de pourcentage.",
                "Aucune dérogation n'est permise sur l'exigence de vérification d'identité du client.",
                "Chaque dérogation accordée est consignée dans le registre des exceptions de la banque.",
            ]),
            ("Niveaux d'autorisation", [
                "Un conseiller peut approuver un prêt hypothécaire jusqu'à 500 000 $.",
                "Un directeur de succursale approuve les prêts entre 500 000 $ et 1 000 000 $.",
                "Les prêts supérieurs à 1 000 000 $ sont transmis au comité de crédit régional.",
                "Un dossier comportant une dérogation doit être approuvé par le niveau d'autorisation supérieur.",
                "Un conseiller ne peut jamais approuver un dossier dans lequel il a un intérêt personnel.",
            ]),
            ("Délais de traitement", [
                "Un accusé de réception est envoyé au client dans un délai de un jour ouvrable.",
                "Une décision est rendue dans les cinq jours ouvrables suivant la réception d'un dossier complet.",
                "Le délai est porté à dix jours ouvrables lorsqu'une dérogation est demandée.",
                "Le client est informé par écrit de tout refus ainsi que des motifs de celui-ci.",
                "Une approbation demeure valide pendant 120 jours à compter de la date de la décision.",
            ]),
        ]),
    ],
)

GUIDE_ASSURANCE = (
    "Guide de l'assurance emprunteur",
    [
        ("Protections offertes", [
            ("Assurance vie", [
                "L'assurance vie rembourse le solde du prêt au décès de l'emprunteur.",
                "La couverture débute à la date de signature du contrat de prêt.",
                "L'assurance couvre le capital restant dû, jusqu'à un maximum de 1 000 000 $.",
                "L'âge maximal à la souscription est de 65 ans.",
                "La prime est ajoutée au paiement mensuel et varie selon l'âge et le montant assuré.",
            ]),
            ("Assurance invalidité", [
                "L'assurance invalidité prend en charge les paiements mensuels lorsque l'emprunteur ne peut plus travailler.",
                "Un délai de carence de 60 jours s'applique avant le début des prestations.",
                "Les prestations sont versées pendant un maximum de 24 mois par réclamation.",
                "Une invalidité causée par une chirurgie esthétique n'est pas couverte.",
                "Un certificat médical doit confirmer l'invalidité chaque mois.",
            ]),
            ("Maladies graves", [
                "L'assurance maladies graves verse un montant forfaitaire au diagnostic d'une maladie couverte.",
                "Le cancer, l'infarctus et l'accident vasculaire cérébral font partie des maladies couvertes.",
                "Le montant forfaitaire correspond au solde du prêt, jusqu'à 250 000 $.",
                "Un délai de survie de 30 jours après le diagnostic est exigé.",
                "Cette protection est facultative et peut être ajoutée au contrat avant l'âge de 60 ans.",
            ]),
        ]),
        ("Réclamations", [
            ("Déclaration du sinistre", [
                "L'emprunteur ou ses proches doivent déclarer le sinistre dans les 30 jours suivant l'événement.",
                "La déclaration se fait par téléphone auprès du service des réclamations ou en succursale.",
                "Un numéro de dossier est remis immédiatement au déclarant.",
                "Le déclarant peut suivre l'état de sa réclamation dans l'application mobile de la banque.",
                "Une déclaration tardive peut être acceptée si le retard est justifié.",
            ]),
            ("Documents requis", [
                "Le formulaire de réclamation dûment rempli et signé est obligatoire.",
                "En cas de décès, un certificat de décès officiel doit être fourni.",
                "En cas d'invalidité, un rapport du médecin traitant est exigé.",
                "Les pièces d'identité du demandeur et du bénéficiaire sont vérifiées.",
                "L'assureur peut demander des documents additionnels pour compléter l'analyse.",
            ]),
            ("Délais de réponse", [
                "L'assureur confirme la réception du dossier dans les 48 heures.",
                "Une décision est rendue dans les 15 jours ouvrables suivant la réception d'un dossier complet.",
                "Le paiement est versé directement à la banque pour réduire le solde du prêt.",
                "En cas de refus, le client dispose de 60 jours pour demander une révision.",
                "Le client peut s'adresser à l'ombudsman de la banque si le désaccord persiste.",
            ]),
        ]),
    ],
)


def build_pdf(path: Path, document):
    titre, chapitres = document
    styles = getSampleStyleSheet()
    story = [Paragraph(titre, styles["Title"]), Spacer(1, 12)]
    for i, (chapitre, sections) in enumerate(chapitres, start=1):
        if i > 1:
            story.append(PageBreak())  # un chapitre par page
        story.append(Paragraph(f"Chapitre {i} : {chapitre}", styles["Heading1"]))
        for j, (section, paragraphes) in enumerate(sections, start=1):
            story.append(Paragraph(f"Section {i}.{j} : {section}", styles["Heading2"]))
            for p in paragraphes:
                story.append(Paragraph(p, styles["Normal"]))
                story.append(Spacer(1, 6))
    path.parent.mkdir(parents=True, exist_ok=True)
    SimpleDocTemplate(str(path), pagesize=letter, title=titre).build(story)
    print("créé :", path)


if __name__ == "__main__":
    base = Path("samples")

    # Version 2 = copie de la v1 avec UN seul paragraphe changé (section 1.2, paragraphe 2)
    politique_v2 = copy.deepcopy(POLITIQUE_CREDIT)
    politique_v2[1][0][1][1][1][1] = (
        "La mise de fonds minimale est de 10 % du prix d'achat pour une résidence principale."
    )

    build_pdf(base / "step1" / "politique_credit.pdf", POLITIQUE_CREDIT)
    build_pdf(base / "step2" / "politique_credit.pdf", politique_v2)
    build_pdf(base / "step3" / "politique_credit.pdf", politique_v2)
    build_pdf(base / "step3" / "guide_assurance.pdf", GUIDE_ASSURANCE)
