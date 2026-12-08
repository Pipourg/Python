import hashlib
import json
import logging
import shutil
import sqlite3
from datetime import datetime
from fnmatch import fnmatch
from pathlib import Path

import typer

app = typer.Typer(help="Outil de backup simple")
logger = logging.getLogger("backup")


def charger_config(chemin: str) -> dict:
    with open(chemin, encoding="utf-8") as f:
        config = json.load(f)
    for cle in ("sources", "destination"):
        if cle not in config:
            raise KeyError(cle)
    return config


def configurer_logs(fichier_log: str) -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(fichier_log, encoding="utf-8"),
        ],
    )


def est_exclu(chemin: Path, exclusions: list[str]) -> bool:
    return any(
        fnmatch(partie, motif) for partie in chemin.parts for motif in exclusions
    )


def calculer_hash(chemin: Path) -> str:
    with open(chemin, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def ouvrir_base(chemin: str) -> sqlite3.Connection:
    conn = sqlite3.connect(chemin)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS fichiers (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            sauvegarde TEXT NOT NULL,
            chemin     TEXT NOT NULL,
            extension  TEXT NOT NULL,
            taille     INTEGER NOT NULL,
            hash       TEXT NOT NULL
        )
    """)
    return conn


def faire_sauvegarde(
    sources: list[str],
    destination: str,
    exclusions: list[str],
    conn: sqlite3.Connection,
) -> int:
    nom = datetime.now().strftime("backup_%Y%m%d_%H%M%S")
    dossier = Path(destination) / nom
    lignes = []

    for source in sources:
        source = Path(source)
        if not source.is_dir():
            logger.error("Source introuvable : %s", source)
            continue

        for fichier in source.rglob("*"):
            relatif = fichier.relative_to(source)
            if not fichier.is_file() or est_exclu(relatif, exclusions):
                continue

            copie = dossier / source.name / relatif
            try:
                copie.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(fichier, copie)
                taille = fichier.stat().st_size
                empreinte = calculer_hash(fichier)
            except OSError as e:
                logger.error("Impossible de copier %s : %s", fichier, e)
                continue

            extension = fichier.suffix.lower() or "(aucune)"
            lignes.append((nom, str(fichier), extension, taille, empreinte))

    with conn:
        conn.executemany(
            "INSERT INTO fichiers (sauvegarde, chemin, extension, taille, hash) "
            "VALUES (?, ?, ?, ?, ?)",
            lignes,
        )
    logger.info("%d fichier(s) sauvegardé(s) dans %s", len(lignes), dossier)
    return len(lignes)


def top_fichiers(conn: sqlite3.Connection, nombre: int) -> list[tuple]:
    return conn.execute(
        "SELECT chemin, taille FROM fichiers "
        "WHERE sauvegarde = (SELECT MAX(sauvegarde) FROM fichiers) "
        "ORDER BY taille DESC LIMIT ?",
        (nombre,),
    ).fetchall()


def repartition_extensions(conn: sqlite3.Connection) -> list[tuple]:
    return conn.execute(
        "SELECT extension, COUNT(*), SUM(taille) FROM fichiers "
        "WHERE sauvegarde = (SELECT MAX(sauvegarde) FROM fichiers) "
        "GROUP BY extension ORDER BY COUNT(*) DESC"
    ).fetchall()


def doublons(conn: sqlite3.Connection) -> list[tuple]:
    return conn.execute(
        "SELECT hash, chemin FROM fichiers "
        "WHERE sauvegarde = (SELECT MAX(sauvegarde) FROM fichiers) "
        "AND hash IN ("
        "    SELECT hash FROM fichiers "
        "    WHERE sauvegarde = (SELECT MAX(sauvegarde) FROM fichiers) "
        "    GROUP BY hash HAVING COUNT(*) > 1"
        ") ORDER BY hash"
    ).fetchall()


def preparer(chemin_config: str) -> tuple[dict, sqlite3.Connection]:
    try:
        config = charger_config(chemin_config)
    except FileNotFoundError:
        typer.echo(f"Erreur : fichier de configuration introuvable ({chemin_config})")
        raise typer.Exit(1) from None
    except json.JSONDecodeError as e:
        typer.echo(f"Erreur : JSON invalide dans {chemin_config} ({e})")
        raise typer.Exit(1) from None
    except KeyError as e:
        typer.echo(f"Erreur : clé manquante dans la configuration : {e}")
        raise typer.Exit(1) from None

    configurer_logs(config.get("fichier_log", "backup.log"))
    conn = ouvrir_base(config.get("base", "backup.db"))
    return config, conn


@app.command()
def sauvegarder(config: str = "config.json") -> None:
    """Sauvegarde les dossiers listés dans la configuration."""
    conf, conn = preparer(config)
    faire_sauvegarde(
        conf["sources"], conf["destination"], conf.get("exclusions", []), conn
    )
    conn.close()


@app.command()
def top(nombre: int = 10, config: str = "config.json") -> None:
    """Affiche les plus gros fichiers de la dernière sauvegarde."""
    _, conn = preparer(config)
    for chemin, taille in top_fichiers(conn, nombre):
        print(f"{taille:>12} octets  {chemin}")
    conn.close()


@app.command()
def extensions(config: str = "config.json") -> None:
    """Affiche la répartition des fichiers par extension."""
    _, conn = preparer(config)
    for extension, nb, taille in repartition_extensions(conn):
        print(f"{extension:<10} {nb:>5} fichier(s) {taille:>12} octets")
    conn.close()


@app.command(name="doublons")
def afficher_doublons(config: str = "config.json") -> None:
    """Affiche les fichiers en double (même contenu)."""
    _, conn = preparer(config)
    resultats = doublons(conn)
    if not resultats:
        print("Aucun doublon.")
    for empreinte, chemin in resultats:
        print(f"{empreinte[:10]}  {chemin}")
    conn.close()


def main() -> None:
    app()


if __name__ == "__main__":
    main()
