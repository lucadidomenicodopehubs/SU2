#!/usr/bin/env python3
"""
Setup credenziali Kaggle API.
Eseguire una sola volta: python setup.py
"""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

KAGGLE_DIR = Path.home() / ".kaggle"
KAGGLE_JSON = KAGGLE_DIR / "kaggle.json"


def print_banner():
    print()
    print("=" * 56)
    print("  SU2 su Kaggle — Configurazione Credenziali API")
    print("=" * 56)
    print()


def install_kaggle_pip():
    """Installa la libreria kaggle se mancante."""
    try:
        import kaggle  # noqa: F401
        return True
    except ImportError:
        pass
    print("[1/4] Installazione libreria kaggle...")
    result = subprocess.run(
        [sys.executable, "-m", "pip", "install", "--quiet", "kaggle"],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        print(f"  ERRORE: {result.stderr.strip()}")
        print("  Prova manualmente: pip install kaggle")
        return False
    print("  OK — kaggle installato.")
    return True


def get_credentials():
    """Ottieni le credenziali dall'utente."""
    print("[2/4] Configurazione credenziali API Kaggle")
    print()
    print("  Hai bisogno del file kaggle.json scaricato da:")
    print("  https://www.kaggle.com/settings  →  sezione API  →  Create New Token")
    print()

    # Controlla se esiste già
    if KAGGLE_JSON.exists():
        try:
            creds = json.loads(KAGGLE_JSON.read_text())
            if creds.get("username") and creds.get("key"):
                print(f"  Credenziali esistenti trovate per: {creds['username']}")
                resp = input("  Vuoi sovrascriverle? [s/N]: ").strip().lower()
                if resp != "s":
                    return creds
        except (json.JSONDecodeError, KeyError):
            pass

    print("  Scegli come inserire le credenziali:")
    print("    [1] Fornisci il percorso del file kaggle.json scaricato")
    print("    [2] Inserisci username e API key manualmente")
    print()
    choice = input("  Scelta [1/2]: ").strip()

    if choice == "1":
        path = input("  Percorso del file kaggle.json: ").strip()
        path = Path(path).expanduser()
        if not path.exists():
            print(f"  ERRORE: file non trovato: {path}")
            sys.exit(1)
        try:
            creds = json.loads(path.read_text())
            if not creds.get("username") or not creds.get("key"):
                raise ValueError("username o key mancanti")
            return creds
        except (json.JSONDecodeError, ValueError) as e:
            print(f"  ERRORE: file non valido — {e}")
            sys.exit(1)
    else:
        username = input("  Kaggle username: ").strip()
        key = input("  Kaggle API key: ").strip()
        if not username or not key:
            print("  ERRORE: username e key sono obbligatori.")
            sys.exit(1)
        return {"username": username, "key": key}


def save_credentials(creds):
    """Salva le credenziali in ~/.kaggle/kaggle.json con permessi corretti."""
    print("[3/4] Salvataggio credenziali...")
    KAGGLE_DIR.mkdir(parents=True, exist_ok=True)
    KAGGLE_JSON.write_text(json.dumps(creds, indent=2))
    os.chmod(KAGGLE_JSON, 0o600)
    print(f"  OK — salvato in {KAGGLE_JSON} (permessi 600)")


def verify_connection(creds):
    """Verifica che le credenziali funzionino."""
    print("[4/4] Verifica connessione API Kaggle...")
    os.environ["KAGGLE_USERNAME"] = creds["username"]
    os.environ["KAGGLE_KEY"] = creds["key"]

    result = subprocess.run(
        ["kaggle", "kernels", "list", "--mine", "--page-size", "1"],
        capture_output=True, text=True,
    )

    # kaggle CLI potrebbe non essere nel PATH, prova con python -m
    if result.returncode != 0 and "not found" in (result.stderr + str(result.returncode)):
        result = subprocess.run(
            [sys.executable, "-m", "kaggle", "kernels", "list", "--mine", "--page-size", "1"],
            capture_output=True, text=True,
        )

    if result.returncode == 0:
        print(f"  OK — connesso come: {creds['username']}")
        return True
    else:
        # Potrebbe dare errore ma le credenziali essere comunque valide
        # (es. nessun kernel ancora creato)
        if "401" in result.stderr or "unauthorized" in result.stderr.lower():
            print("  ERRORE: credenziali non valide (401 Unauthorized)")
            print("  Rigenera il token da https://www.kaggle.com/settings")
            return False
        else:
            print(f"  OK — credenziali salvate per: {creds['username']}")
            print(f"  (nota: {result.stderr.strip() or 'nessun kernel trovato, normale per account nuovi'})")
            return True


def main():
    print_banner()

    if not install_kaggle_pip():
        sys.exit(1)

    creds = get_credentials()
    save_credentials(creds)

    if verify_connection(creds):
        print()
        print("=" * 56)
        print("  SETUP COMPLETATO!")
        print()
        print("  Ora puoi lanciare simulazioni con:")
        print("    python run.py")
        print()
        print("  Oppure scegliere un caso specifico:")
        print("    python run.py --case naca0012_euler")
        print("=" * 56)
        print()
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
