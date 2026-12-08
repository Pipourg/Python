import json
import sqlite3
import threading
import time
import requests
import typer
from bs4 import BeautifulSoup

app = typer.Typer(help="Telechargement parallele de flux RSS")

semaphore = threading.Semaphore(2)
lock = threading.Lock()
articles = []


def get_flux(url):
    print(f"{url} en attente")
    with semaphore:
        print(f"{url} semaphore acquis")

        response = requests.get(
            url,
            headers={"User-Agent": "cours-python/1.0"},
            timeout=10,
        )
        response.raise_for_status()

        soup = BeautifulSoup(response.content, "xml")
        for item in soup.find_all("item"):
            titre = item.find("title").get_text(strip=True)
            lien = item.find("link").get_text(strip=True)
            with lock:
                articles.append((titre, lien))

    print(f"{url} semaphore libere")


@app.command()
def telecharger(sources: str = "sources.json", db: str = "rss.db"):
    with open(sources) as f:
        urls = json.load(f)

    start = time.perf_counter()

    threads = []
    for url in urls:
        th = threading.Thread(target=get_flux, args=(url,))
        threads.append(th)
        th.start()

    for thread in threads:
        thread.join()

    delay = time.perf_counter() - start
    print(f"\n{len(articles)} articles telecharges en {delay:.1f}s")

    conn = sqlite3.connect(db)
    with conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS articles (
                id    INTEGER PRIMARY KEY AUTOINCREMENT,
                titre TEXT NOT NULL,
                lien  TEXT UNIQUE
            )
        """)
        conn.executemany(
            "INSERT OR IGNORE INTO articles (titre, lien) VALUES (?, ?)",
            articles,
        )
    conn.close()
    print(f"Articles enregistres dans {db}")


def main():
    app()


if __name__ == "__main__":
    main()
