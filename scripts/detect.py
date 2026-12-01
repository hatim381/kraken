"""Détecte le type d'un dépôt de job Kraken : dbt, notebook ou python.

Usage : python scripts/detect.py [chemin_du_depot]   (défaut : dossier courant)

- Exactement un type trouvé : affiche le type, code de sortie 0.
- Aucun ou plusieurs types : message d'erreur explicite, code de sortie 1.
- Dans GitHub Actions, écrit aussi `type=<type>` dans $GITHUB_OUTPUT
  pour que les étapes suivantes du workflow puissent l'utiliser.
"""

import os
import sys
from pathlib import Path

# Une règle par type : la liste des fichiers qui doivent TOUS exister à la racine.
RULES = {
    "dbt": ["dbt_project.yml"],
    "notebook": ["main.ipynb"],
    "python": ["requirements.txt", "app/main.py"],
}


def detect(repo: Path) -> list[str]:
    """Renvoie la liste des types dont la règle correspond."""
    found = []
    for job_type, files in RULES.items():
        if all((repo / f).is_file() for f in files):
            found.append(job_type)
    return found


def main() -> int:
    repo = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    if not repo.is_dir():
        print(f"kraken: dossier introuvable : {repo}", file=sys.stderr)
        return 1

    found = detect(repo)

    if len(found) == 0:
        print(
            "kraken: aucun type détecté — il faut dbt_project.yml (dbt), "
            "main.ipynb (notebook) ou requirements.txt + app/main.py (python).",
            file=sys.stderr,
        )
        return 1

    if len(found) > 1:
        print(
            f"kraken: {len(found)} types détectés ({', '.join(found)}) — "
            "un dépôt doit correspondre à exactement un type.",
            file=sys.stderr,
        )
        return 1

    job_type = found[0]
    print(job_type)

    github_output = os.environ.get("GITHUB_OUTPUT")
    if github_output:
        with open(github_output, "a", encoding="utf-8") as fh:
            fh.write(f"type={job_type}\n")

    return 0


if __name__ == "__main__":
    sys.exit(main())
