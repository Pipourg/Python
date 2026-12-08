import json
from pathlib import Path

import pytest

from exercices.exfinal import (
    calculer_hash,
    charger_config,
    doublons,
    est_exclu,
    faire_sauvegarde,
    ouvrir_base,
    repartition_extensions,
    top_fichiers,
)


def test_est_exclu() -> None:
    assert est_exclu(Path("brouillon.tmp"), ["*.tmp"])
    assert est_exclu(Path(".git/config"), [".git"])
    assert not est_exclu(Path("notes.txt"), ["*.tmp"])


def test_meme_contenu_meme_hash(tmp_path: Path) -> None:
    (tmp_path / "a.txt").write_text("bonjour")
    (tmp_path / "b.txt").write_text("bonjour")
    (tmp_path / "c.txt").write_text("autre chose")
    assert calculer_hash(tmp_path / "a.txt") == calculer_hash(tmp_path / "b.txt")
    assert calculer_hash(tmp_path / "a.txt") != calculer_hash(tmp_path / "c.txt")


def test_config_cle_manquante(tmp_path: Path) -> None:
    fichier = tmp_path / "config.json"
    fichier.write_text(json.dumps({"sources": ["a"]}))
    with pytest.raises(KeyError):
        charger_config(str(fichier))


def test_sauvegarde_et_analyses(tmp_path: Path) -> None:
    source = tmp_path / "source"
    source.mkdir()
    (source / "a.jpg").write_bytes(b"x" * 100)
    (source / "copie_a.jpg").write_bytes(b"x" * 100)
    (source / "notes.txt").write_text("hello")
    (source / "brouillon.tmp").write_text("exclu")

    conn = ouvrir_base(":memory:")
    nb = faire_sauvegarde([str(source)], str(tmp_path / "sauvegardes"), ["*.tmp"], conn)

    assert nb == 3
    assert top_fichiers(conn, 1)[0][1] == 100
    assert repartition_extensions(conn)[0][:2] == (".jpg", 2)
    assert len(doublons(conn)) == 2
    conn.close()


def main() -> None:
    raise SystemExit(pytest.main([__file__]))


if __name__ == "__main__":
    main()

