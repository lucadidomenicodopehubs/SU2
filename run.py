#!/usr/bin/env python3
"""
Lancia simulazioni SU2 CFD su Kaggle via API.

Uso:
    python run.py                          # caso default (naca0012_euler)
    python run.py --case flat_plate_laminar
    python run.py --no-wait                # upload senza attendere
    python run.py --download-only          # scarica ultimo risultato
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent.resolve()
CONFIGS_DIR = SCRIPT_DIR / "configs"
TEMPLATE_NOTEBOOK = SCRIPT_DIR / "notebooks" / "su2_template.ipynb"
RESULTS_DIR = SCRIPT_DIR / "results"

AVAILABLE_CASES = {
    "naca0012_euler": {
        "description": "NACA 0012 inviscido, Mach 0.8, AoA 1.25°",
        "time": "~18 min (12 compilazione + 6 simulazione)",
    },
    "flat_plate_laminar": {
        "description": "Lastra piana laminare, validazione Blasius",
        "time": "~15 min",
    },
    "channel_bump": {
        "description": "Flusso interno in canale con bump",
        "time": "~15 min",
    },
}

KERNEL_SLUG_PREFIX = "su2-cfd"


def check_credentials():
    """Verifica che le credenziali Kaggle siano configurate."""
    kaggle_json = Path.home() / ".kaggle" / "kaggle.json"
    if not kaggle_json.exists():
        print("ERRORE: credenziali Kaggle non configurate.")
        print("Esegui prima: python setup.py")
        sys.exit(1)
    creds = json.loads(kaggle_json.read_text())
    if not creds.get("username") or not creds.get("key"):
        print("ERRORE: file kaggle.json non valido.")
        print("Esegui: python setup.py")
        sys.exit(1)
    return creds


def load_config(case_name):
    """Carica il file di configurazione SU2."""
    cfg_file = CONFIGS_DIR / f"{case_name}.cfg"
    if not cfg_file.exists():
        print(f"ERRORE: configurazione '{case_name}' non trovata.")
        print(f"Casi disponibili: {', '.join(AVAILABLE_CASES.keys())}")
        sys.exit(1)
    return cfg_file.read_text()


def build_notebook(case_name, config_content, mpi_procs):
    """Costruisce il notebook Kaggle iniettando la configurazione."""
    template = json.loads(TEMPLATE_NOTEBOOK.read_text())

    # Inietta parametri nel notebook
    params_cell = {
        "cell_type": "code",
        "metadata": {},
        "outputs": [],
        "source": [
            "# === PARAMETRI SIMULAZIONE (generati automaticamente) ===\n",
            f'CASE_NAME = "{case_name}"\n',
            f"MPI_PROCS = {mpi_procs}\n",
            f"CONFIG_CONTENT = \"\"\"{config_content}\"\"\"\n",
        ],
        "execution_count": None,
    }

    # Inserisci la cella parametri come prima cella di codice
    code_cells = [c for c in template["cells"] if c["cell_type"] == "code"]
    md_cells = [c for c in template["cells"] if c["cell_type"] == "markdown"]

    # Metti la cella parametri dopo il primo markdown
    new_cells = []
    first_md_done = False
    for cell in template["cells"]:
        new_cells.append(cell)
        if cell["cell_type"] == "markdown" and not first_md_done:
            new_cells.append(params_cell)
            first_md_done = True

    template["cells"] = new_cells
    return template


def kaggle_cmd(*args):
    """Esegue un comando kaggle CLI."""
    cmd = [sys.executable, "-m", "kaggle"] + list(args)
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result


def push_notebook(notebook_data, creds, case_name):
    """Carica il notebook su Kaggle via API."""
    kernel_slug = f"{KERNEL_SLUG_PREFIX}-{case_name}"
    username = creds["username"]

    # Crea directory temporanea per il push
    push_dir = SCRIPT_DIR / ".kaggle_push"
    push_dir.mkdir(exist_ok=True)

    # Salva notebook
    nb_path = push_dir / "su2_simulation.ipynb"
    nb_path.write_text(json.dumps(notebook_data, indent=1))

    # Crea kernel-metadata.json
    metadata = {
        "id": f"{username}/{kernel_slug}",
        "title": f"SU2 CFD - {case_name}",
        "code_file": "su2_simulation.ipynb",
        "language": "python",
        "kernel_type": "notebook",
        "is_private": True,
        "enable_gpu": False,
        "enable_internet": True,
        "keywords": ["su2", "cfd", "simulation"],
        "dataset_sources": [],
        "competition_sources": [],
        "kernel_sources": [],
    }
    (push_dir / "kernel-metadata.json").write_text(json.dumps(metadata, indent=2))

    print(f"  Upload notebook come: {username}/{kernel_slug}")

    result = kaggle_cmd("kernels", "push", "-p", str(push_dir))
    if result.returncode != 0:
        # Potrebbe essere la prima volta — prova con "push" che crea anche
        stderr = result.stderr.strip()
        if "404" in stderr or "not found" in stderr.lower():
            print("  Primo upload — creazione kernel...")
            result = kaggle_cmd("kernels", "push", "-p", str(push_dir))

    # Cleanup
    shutil.rmtree(push_dir, ignore_errors=True)

    if result.returncode != 0:
        print(f"  ERRORE upload: {result.stderr.strip()}")
        print(f"  stdout: {result.stdout.strip()}")
        sys.exit(1)

    print("  OK — notebook caricato e avviato!")
    return f"{username}/{kernel_slug}"


def wait_for_completion(kernel_ref, timeout_minutes=60):
    """Attendi il completamento del notebook su Kaggle."""
    print(f"\n  Monitoraggio esecuzione (timeout: {timeout_minutes} min)...")
    print("  L'esecuzione include compilazione SU2 (~12 min) + simulazione.\n")

    start = time.time()
    last_status = None

    while True:
        elapsed = (time.time() - start) / 60
        if elapsed > timeout_minutes:
            print(f"\n  TIMEOUT dopo {timeout_minutes} minuti.")
            return False

        result = kaggle_cmd("kernels", "status", kernel_ref)
        output = result.stdout.strip().lower()

        # Estrai stato
        status = "unknown"
        if "running" in output:
            status = "running"
        elif "complete" in output:
            status = "complete"
        elif "error" in output or "fail" in output:
            status = "error"
        elif "queued" in output:
            status = "queued"
        elif "cancel" in output:
            status = "cancelled"

        if status != last_status:
            print(f"  [{elapsed:5.1f} min] Stato: {status}")
            last_status = status

        if status == "complete":
            print(f"\n  Completato in {elapsed:.1f} minuti!")
            return True
        elif status in ("error", "cancelled"):
            print(f"\n  Esecuzione fallita: {status}")
            print(f"  Output: {result.stdout.strip()}")
            return False

        time.sleep(30)


def download_results(kernel_ref):
    """Scarica i risultati del notebook."""
    RESULTS_DIR.mkdir(exist_ok=True)
    print(f"\n  Download risultati in {RESULTS_DIR}/...")

    result = kaggle_cmd("kernels", "output", kernel_ref, "-p", str(RESULTS_DIR))
    if result.returncode != 0:
        print(f"  ERRORE download: {result.stderr.strip()}")
        return False

    files = list(RESULTS_DIR.iterdir())
    if files:
        print(f"\n  {len(files)} file scaricati:")
        for f in sorted(files):
            size = f.stat().st_size
            unit = "KB" if size > 1024 else "B"
            val = size / 1024 if size > 1024 else size
            print(f"    {f.name:40s} {val:8.1f} {unit}")
    else:
        print("  Nessun file di output trovato.")
    return True


def list_cases():
    """Mostra i casi disponibili."""
    print("\nCasi disponibili:\n")
    for name, info in AVAILABLE_CASES.items():
        print(f"  {name:25s} {info['time']:15s}  {info['description']}")
    print()


def main():
    parser = argparse.ArgumentParser(
        description="Lancia simulazioni SU2 CFD su Kaggle via API"
    )
    parser.add_argument(
        "--case", default="naca0012_euler",
        help=f"Caso da simulare (default: naca0012_euler). Opzioni: {', '.join(AVAILABLE_CASES.keys())}",
    )
    parser.add_argument(
        "--mpi", type=int, default=0,
        help="Numero processi MPI (0 = solo OpenMP, default)",
    )
    parser.add_argument(
        "--no-wait", action="store_true",
        help="Carica il notebook senza attendere il completamento",
    )
    parser.add_argument(
        "--download-only", action="store_true",
        help="Scarica risultati dell'ultimo run senza rilanciare",
    )
    parser.add_argument(
        "--list", action="store_true",
        help="Mostra i casi disponibili",
    )
    parser.add_argument(
        "--timeout", type=int, default=60,
        help="Timeout in minuti (default: 60)",
    )
    args = parser.parse_args()

    if args.list:
        list_cases()
        return

    # Banner
    print()
    print("=" * 56)
    print("  SU2 su Kaggle — Avvio Simulazione CFD")
    print("=" * 56)
    print()

    # Verifica credenziali
    creds = check_credentials()
    print(f"  Account Kaggle: {creds['username']}")

    kernel_ref = f"{creds['username']}/{KERNEL_SLUG_PREFIX}-{args.case}"

    # Solo download
    if args.download_only:
        download_results(kernel_ref)
        return

    # Verifica caso
    if args.case not in AVAILABLE_CASES:
        print(f"  ERRORE: caso '{args.case}' non trovato.")
        list_cases()
        sys.exit(1)

    info = AVAILABLE_CASES[args.case]
    print(f"  Caso: {args.case}")
    print(f"  Descrizione: {info['description']}")
    print(f"  Tempo stimato: {info['time']}")
    print()

    # Carica configurazione
    print("[1/4] Caricamento configurazione...")
    config_content = load_config(args.case)
    print(f"  OK — {args.case}.cfg caricato")

    # Costruisci notebook
    print("[2/4] Generazione notebook...")
    notebook = build_notebook(args.case, config_content, args.mpi)
    print("  OK — notebook generato")

    # Upload su Kaggle
    print("[3/4] Upload su Kaggle...")
    push_notebook(notebook, creds, args.case)

    # Attendi o esci
    if args.no_wait:
        print("\n  Notebook in esecuzione su Kaggle.")
        print(f"  Per scaricare i risultati dopo: python run.py --download-only --case {args.case}")
        return

    print("[4/4] Attesa completamento...")
    success = wait_for_completion(kernel_ref, args.timeout)

    if success:
        download_results(kernel_ref)
        print()
        print("=" * 56)
        print("  SIMULAZIONE COMPLETATA!")
        print(f"  Risultati in: {RESULTS_DIR}/")
        print("=" * 56)
        print()


if __name__ == "__main__":
    main()
