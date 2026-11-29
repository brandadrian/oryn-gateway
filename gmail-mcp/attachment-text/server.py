"""MCP-Server "Anhang als Text": liest einen von Gmail heruntergeladenen Anhang und gibt seinen Text zurück.

Ablauf im Chat: get_gmail_attachment_content (gmail-mcp) speichert den Anhang und liefert den Dateipfad,
z. B. /root/.workspace-mcp/attachments/Einladung_<id>.pdf. Dieses Tool bekommt den Pfad (oder nur den
Dateinamen), liest die Datei aus dem gemeinsamen Volume und extrahiert den Text serverseitig.
Nur lesend, nur Dateien im Anhang-Ordner.
"""
import os

from mcp.server.fastmcp import FastMCP
from pypdf import PdfReader

ATTACHMENTS_DIR = os.environ.get("ATTACHMENTS_DIR", "/attachments")
TEXT_SUFFIXES = {".txt", ".csv", ".md", ".json", ".xml", ".html", ".htm", ".ics", ".log"}

mcp = FastMCP("attachment-text")


def _resolve(file_path: str) -> str:
    """Nur den Dateinamen verwenden und im Anhang-Ordner suchen (kein Zugriff ausserhalb)."""
    name = os.path.basename(file_path.strip().replace("\\", "/"))
    if not name:
        raise ValueError("Kein Dateiname angegeben.")
    path = os.path.join(ATTACHMENTS_DIR, name)
    if not os.path.isfile(path):
        raise FileNotFoundError(
            f"Datei '{name}' nicht gefunden. Zuerst get_gmail_attachment_content aufrufen und den "
            "zurückgegebenen Pfad hier übergeben.")
    return path


@mcp.tool()
def get_attachment_text(file_path: str, max_chars: int = 60000) -> str:
    """Gibt den Text eines heruntergeladenen E-Mail-Anhangs zurück (PDF und Textdateien).

    Zuerst den Anhang mit get_gmail_attachment_content herunterladen, dann den dort gemeldeten
    Dateipfad (oder nur den Dateinamen) hier übergeben. PDF-Text wird seitenweise geliefert.
    Gescannte PDFs (nur Bilder) enthalten keinen Text; das wird dann gemeldet.

    Args:
        file_path: Pfad oder Dateiname aus get_gmail_attachment_content.
        max_chars: Maximale Länge der Antwort (Standard 60000 Zeichen).
    """
    path = _resolve(file_path)
    name = os.path.basename(path)
    suffix = os.path.splitext(name)[1].lower()

    if suffix == ".pdf":
        reader = PdfReader(path)
        parts = []
        for i, page in enumerate(reader.pages, start=1):
            text = (page.extract_text() or "").strip()
            parts.append(f"--- Seite {i} ---\n{text}")
        text = "\n\n".join(parts)
        if not any(p.split("\n", 1)[-1].strip() for p in parts):
            return (f"{name}: {len(reader.pages)} Seite(n), aber kein Text enthalten "
                    "(vermutlich ein Scan aus Bildern). Inhalt kann so nicht gelesen werden.")
    elif suffix in TEXT_SUFFIXES:
        with open(path, encoding="utf-8", errors="replace") as f:
            text = f.read()
    else:
        return f"{name}: Dateityp '{suffix or 'unbekannt'}' wird nicht unterstützt (nur PDF und Textdateien)."

    if len(text) > max_chars:
        text = text[:max_chars] + f"\n\n[gekürzt: {len(text) - max_chars} weitere Zeichen]"
    return f"Datei: {name}\n\n{text}"


if __name__ == "__main__":
    mcp.run()
