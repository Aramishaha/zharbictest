"""
Calculatrice en Notation Polonaise Inverse (NPI)
================================================

Version finale avec services de maximum 12 lignes.
Corrections appliquées :
- Imports déplacés au niveau supérieur
- Suppression des noms redéfinis
- Gestion sécurisée des erreurs
"""

import sys
from enum import Enum
from typing import Optional, Tuple
from dataclasses import dataclass


# Constantes pour les opérateurs
OPERATEURS = '+-*/'
OP_ADDITION = '+'
OP_SOUSTRACTION = '-'
OP_MULTIPLICATION = '*'
OP_DIVISION = '/'
EPSILON = 1e-10  # Tolérance pour comparaison de flottants


class CodeErreur(Enum):
    """Codes d'erreur."""
    AUCUNE = 0
    FICHIER_INEXISTANT = 1
    FICHIER_VIDE = 2
    FORMAT_INVALIDE = 3
    NOMBRE_OPERATEURS = 4
    DIVISION_ZERO = 5
    PILE_VIDE = 6
    PILE_NON_UNIQUE = 7
    CALCUL_IMPOSSIBLE = 8


@dataclass
class Resultat:
    """Résultat d'une opération."""
    succes: bool
    valeur: float = 0.0
    erreur: CodeErreur = CodeErreur.AUCUNE
    message: str = ""


class Pile:
    """Pile LIFO pour le calcul NPI."""

    def __init__(self):
        self._donnees = []

    def empiler(self, valeur: float):
        """Ajoute une valeur au sommet."""
        self._donnees.append(valeur)

    def depiler(self) -> Optional[float]:
        """Retire et retourne la valeur au sommet."""
        if not self._donnees:
            return None
        return self._donnees.pop()

    def taille(self) -> int:
        """Retourne le nombre d'éléments."""
        return len(self._donnees)


# ============================================================================
# SERVICE S1 - SAISIE
# ============================================================================

def s1_saisir_chaine(nom_fichier: str) -> Tuple[Resultat, str]:
    """S1 - Lit la chaîne de calcul depuis un fichier."""
    try:
        with open(nom_fichier, 'r', encoding='utf-8') as f:
            chaine = f.readline().strip()
    except FileNotFoundError:
        msg = f"Fichier '{nom_fichier}' introuvable"
        return Resultat(False, 0, CodeErreur.FICHIER_INEXISTANT, msg), ""
    except (IOError, OSError) as e:
        msg = f"Erreur de lecture du fichier : {str(e)}"
        return Resultat(False, 0, CodeErreur.FICHIER_INEXISTANT, msg), ""

    if not chaine:
        return Resultat(False, 0, CodeErreur.FICHIER_VIDE, "Fichier vide"), ""

    msg = f"Chaîne lue : '{chaine}'"
    return Resultat(True, 0, CodeErreur.AUCUNE, msg), chaine


# ============================================================================
# SERVICE S2 - VALIDATION
# ============================================================================

def s2_1_compter_operateurs(chaine: str) -> int:
    """S2.1 - Compte les opérateurs (+, -, *, /)."""
    return sum(1 for c in chaine if c in OPERATEURS)


def s2_2_compter_operandes(chaine: str) -> int:
    """S2.2 - Compte les nombres dans la chaîne."""
    compte = 0
    for token in chaine.split():
        try:
            float(token)
            compte += 1
        except ValueError:
            pass
    return compte


def s2_3_verifier_regle_dyadique(nb_operandes: int,
                                 nb_operateurs: int) -> bool:
    """S2.3 - Vérifie : nb_operateurs == nb_operandes - 1."""
    return nb_operateurs == nb_operandes - 1


def s2_verifier_operandes_minimum(nb_operandes: int) -> Optional[Resultat]:
    """Vérifie qu'il y a au moins 2 opérandes."""
    if nb_operandes < 2:
        msg = f"Il faut au moins 2 nombres (trouvé : {nb_operandes})"
        return Resultat(False, 0, CodeErreur.CALCUL_IMPOSSIBLE, msg)
    return None


def s2_verifier_regle(nb_operandes: int,
                      nb_operateurs: int) -> Optional[Resultat]:
    """Vérifie la règle dyadique."""
    if not s2_3_verifier_regle_dyadique(nb_operandes, nb_operateurs):
        msg = f"{nb_operandes} nombres → {nb_operandes-1} opérateurs requis"
        return Resultat(False, 0, CodeErreur.NOMBRE_OPERATEURS, msg)
    return None


def s2_valider_chaine(chaine: str) -> Resultat:
    """S2 - Valide la chaîne de calcul."""
    if not chaine:
        return Resultat(False, 0, CodeErreur.FORMAT_INVALIDE, "Chaîne vide")

    nb_operateurs = s2_1_compter_operateurs(chaine)
    nb_operandes = s2_2_compter_operandes(chaine)

    erreur = s2_verifier_operandes_minimum(nb_operandes)
    if erreur:
        return erreur

    erreur = s2_verifier_regle(nb_operandes, nb_operateurs)
    if erreur:
        return erreur

    msg = f"Valide : {nb_operandes} nombres, {nb_operateurs} opérateurs"
    return Resultat(True, 0, CodeErreur.AUCUNE, msg)


# ============================================================================
# SERVICE S3 - CALCUL
# ============================================================================

def est_nombre(token: str) -> bool:
    """Vérifie si un token est un nombre."""
    try:
        float(token)
        return True
    except ValueError:
        return False


def calculer_operation(operateur: str, a: float, b: float) -> Tuple[bool, float]:
    """Calcule a op b. Retourne (succès, résultat)."""
    if operateur == OP_ADDITION:
        return True, a + b
    if operateur == OP_SOUSTRACTION:
        return True, a - b
    if operateur == OP_MULTIPLICATION:
        return True, a * b
    if operateur == OP_DIVISION and abs(b) >= EPSILON:
        return True, a / b
    return False, 0.0


def s3_traiter_nombre(pile: Pile, token: str):
    """Empile un nombre."""
    pile.empiler(float(token))


def s3_traiter_operateur(pile: Pile,
                         token: str) -> Optional[Resultat]:
    """Traite un opérateur. Retourne une erreur si problème."""
    b = pile.depiler()
    a = pile.depiler()

    if a is None or b is None:
        msg = f"Pas assez d'opérandes pour '{token}'"
        return Resultat(False, 0, CodeErreur.PILE_VIDE, msg)

    if token == OP_DIVISION and abs(b) < EPSILON:
        msg = "Division par zéro"
        return Resultat(False, 0, CodeErreur.DIVISION_ZERO, msg)

    succes, resultat = calculer_operation(token, a, b)
    if succes:
        pile.empiler(resultat)
        return None
    return Resultat(False, 0, CodeErreur.DIVISION_ZERO, "Division par zéro")


def s3_traiter_token(pile: Pile, token: str) -> Optional[Resultat]:
    """Traite un token (nombre ou opérateur)."""
    if est_nombre(token):
        s3_traiter_nombre(pile, token)
        return None
    if token in OPERATEURS:
        return s3_traiter_operateur(pile, token)
    return None


def s3_calculer_npi(chaine: str) -> Resultat:
    """S3 - Calcule l'expression en NPI."""
    pile = Pile()

    for token in chaine.split():
        erreur = s3_traiter_token(pile, token)
        if erreur:
            return erreur

    if pile.taille() != 1:
        msg = f"Pile contient {pile.taille()} éléments au lieu de 1"
        return Resultat(False, 0, CodeErreur.PILE_NON_UNIQUE, msg)

    valeur = pile.depiler()
    msg = f"Résultat = {valeur:.2f}"
    return Resultat(True, valeur, CodeErreur.AUCUNE, msg)


# ============================================================================
# SERVICE S4 - AFFICHAGE
# ============================================================================

def s4_afficher_resultat(res: Resultat):
    """S4 - Affiche le résultat."""
    print("\n" + "╔" + "═" * 60 + "╗")
    print("║" + " " * 17 + "RÉSULTAT NPI" + " " * 31 + "║")
    print("╠" + "═" * 60 + "╣")

    if res.succes:
        print("║ ✓ SUCCÈS" + " " * 51 + "║")
        print("║ Résultat : " + f"{res.valeur:<47.2f}" + "║")
    else:
        print("║ ✗ ERREUR" + " " * 51 + "║")
        msg = res.message[:58] if len(res.message) > 58 else res.message
        print(f"║ {msg:<58} ║")

    print("╚" + "═" * 60 + "╝\n")


# ============================================================================
# SERVICE S5 - GESTION DES ERREURS
# ============================================================================

def s5_obtenir_message(code: CodeErreur) -> str:
    """Retourne le message d'erreur."""
    messages = {
        CodeErreur.FICHIER_INEXISTANT: "Fichier introuvable",
        CodeErreur.FICHIER_VIDE: "Fichier vide",
        CodeErreur.FORMAT_INVALIDE: "Format invalide",
        CodeErreur.NOMBRE_OPERATEURS: "Règle n-1 violée",
        CodeErreur.DIVISION_ZERO: "Division par zéro",
        CodeErreur.PILE_VIDE: "Pas assez d'opérandes",
        CodeErreur.PILE_NON_UNIQUE: "Trop d'opérandes",
        CodeErreur.CALCUL_IMPOSSIBLE: "Calcul impossible"
    }
    return messages.get(code, "Erreur inconnue")


def s5_afficher_erreur(code: CodeErreur, details: str):
    """S5 - Affiche une erreur."""
    print("\n╔" + "═" * 60 + "╗")
    print("║" + " " * 22 + "ERREUR" + " " * 32 + "║")
    print("╠" + "═" * 60 + "╣")

    type_msg = s5_obtenir_message(code)
    print(f"║ Type : {type_msg:<52} ║")

    if details and len(details) <= 50:
        print(f"║ {details:<58} ║")

    print("╚" + "═" * 60 + "╝\n")


# ============================================================================
# PROGRAMME PRINCIPAL
# ============================================================================

def afficher_entete():
    """Affiche l'en-tête du programme."""
    print("\n╔" + "═" * 60 + "╗")
    titre = "CALCULATRICE NOTATION POLONAISE INVERSE"
    print("║" + " " * 12 + titre + " " * 9 + "║")
    print("╚" + "═" * 60 + "╝\n")


def afficher_validation(nb_operateurs: int, nb_operandes: int, 
                       regle_ok: bool):
    """Affiche les résultats de validation."""
    print(f"   S2.1 : Opérateurs = {nb_operateurs}")
    print(f"   S2.2 : Nombres = {nb_operandes}")
    print(f"   S2.3 : Règle n-1 = {'✓' if regle_ok else '✗'}")


def afficher_pied():
    """Affiche le pied de page."""
    print("╔" + "═" * 60 + "╗")
    print("║" + " " * 17 + "Programme terminé !" + " " * 24 + "║")
    print("╚" + "═" * 60 + "╝\n")


def traiter_etape1(nom_fichier: str) -> Tuple[Optional[int], str]:
    """Traite l'étape 1 (saisie). Retourne (code_erreur, chaine)."""
    print("[ ÉTAPE 1 ] Saisie de la chaîne")
    res, chaine = s1_saisir_chaine(nom_fichier)
    if not res.succes:
        s5_afficher_erreur(res.erreur, res.message)
        print("💡 Vérifiez que le fichier existe")
        return res.erreur.value, ""
    print(f"   ✓ {res.message}\n")
    return None, chaine


def traiter_etape2(chaine: str) -> Optional[int]:
    """Traite l'étape 2 (validation). Retourne code_erreur si erreur."""
    print("[ ÉTAPE 2 ] Validation")
    nb_operateurs = s2_1_compter_operateurs(chaine)
    nb_operandes = s2_2_compter_operandes(chaine)
    regle_ok = s2_3_verifier_regle_dyadique(nb_operandes, nb_operateurs)
    afficher_validation(nb_operateurs, nb_operandes, regle_ok)

    res = s2_valider_chaine(chaine)
    if not res.succes:
        print()
        s5_afficher_erreur(res.erreur, res.message)
        print("💡 Pour n nombres, il faut n-1 opérateurs\n")
        return res.erreur.value
    print(f"   ✓ {res.message}\n")
    return None


def traiter_etape3(chaine: str) -> Tuple[Optional[int], Optional[Resultat]]:
    """Traite l'étape 3 (calcul). Retourne (code_erreur, resultat)."""
    print("[ ÉTAPE 3 ] Calcul NPI")
    print(f"   Expression : {chaine}")
    print("   Méthode : Pile LIFO\n")

    res = s3_calculer_npi(chaine)
    if not res.succes:
        s5_afficher_erreur(res.erreur, res.message)
        return res.erreur.value, None
    print("   ✓ Calcul réussi !\n")
    return None, res


def main():
    """Programme principal."""
    afficher_entete()
    nom_fichier = sys.argv[1] if len(sys.argv) > 1 else "calcul.txt"
    print(f"📁 Fichier : {nom_fichier}\n")

    code_erreur_etape1, chaine = traiter_etape1(nom_fichier)
    if code_erreur_etape1:
        return code_erreur_etape1

    code_erreur_etape2 = traiter_etape2(chaine)
    if code_erreur_etape2:
        return code_erreur_etape2

    code_erreur_etape3, resultat = traiter_etape3(chaine)
    if code_erreur_etape3:
        return code_erreur_etape3

    print("[ ÉTAPE 4 ] Affichage du résultat")
    s4_afficher_resultat(resultat)
    afficher_pied()
    return 0


if __name__ == "__main__":
    sys.exit(main())