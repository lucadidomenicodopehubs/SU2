# Guida Completa — SU2 su Kaggle

## Cos'è SU2?

SU2 (Stanford University Unstructured) è un solver CFD open-source per:
- **Fluidodinamica computazionale** — simulazione di flussi attorno a corpi (aerei, auto, turbine)
- **Ottimizzazione aerodinamica** — trova la forma che minimizza la resistenza o massimizza la portanza
- **Problemi multi-fisici** — trasferimento di calore, interazione fluido-struttura

Sviluppato alla Stanford University, è usato da NASA, Boeing, Airbus e centinaia di università.

### Versione: 8.4.0 "Harrier" (Gennaio 2026)

---

## Cos'è Kaggle?

Kaggle (di Google) offre notebook Jupyter gratuiti con risorse cloud:
- 4 CPU core, 30 GB RAM
- GPU NVIDIA T4/P100 (30 ore/settimana)
- Fino a 12 ore per sessione CPU
- Internet attivo per scaricare software

---

## Come funziona l'integrazione

```
1. Tu esegui: python run.py --case naca0012_euler

2. run.py:
   - Legge la configurazione CFD dal file .cfg
   - Genera un notebook Jupyter con tutto il necessario
   - Lo carica sul tuo account Kaggle via API
   - Lo avvia in esecuzione

3. Su Kaggle (automatico, non devi fare nulla):
   - Installa compilatori C++ e MPI
   - Scarica il codice sorgente SU2 da GitHub
   - Compila SU2 con supporto parallelo
   - Esegue la simulazione CFD
   - Genera grafici di convergenza e pressione
   - Salva tutti i risultati

4. run.py:
   - Controlla lo stato ogni 30 secondi
   - Quando finisce, scarica i risultati in ./results/
```

---

## Guida Step-by-Step per Nuovi Utenti

### 1. Installa Python (se non lo hai)

**Windows:** Scarica da https://www.python.org/downloads/ — spunta "Add to PATH"

**Mac:**
```bash
brew install python3
```

**Linux:**
```bash
sudo apt install python3 python3-pip
```

### 2. Installa Git (se non lo hai)

**Windows:** Scarica da https://git-scm.com/download/win

**Mac/Linux:** Probabilmente già installato. Se no:
```bash
# Mac
brew install git

# Linux
sudo apt install git
```

### 3. Crea account Kaggle

1. Vai su https://www.kaggle.com
2. Clicca "Register" in alto a destra
3. Registrati con Google o email
4. Conferma l'email

### 4. Genera API Token

1. Accedi a https://www.kaggle.com/settings
2. Scorri alla sezione "API"
3. Clicca "Create New Token"
4. Salva il file `kaggle.json` scaricato — ti servirà al prossimo step

### 5. Setup del progetto

```bash
# Clona il repository
git clone https://github.com/lucadidomenicodopehubs/SU2.git
cd SU2

# Configura le credenziali (ti chiede il percorso di kaggle.json)
python setup.py
```

### 6. Lancia la prima simulazione

```bash
python run.py
```

Vedrai:
```
========================================================
  SU2 su Kaggle — Avvio Simulazione CFD
========================================================

  Account Kaggle: tuo_username
  Caso: naca0012_euler
  Descrizione: NACA 0012 inviscido, Mach 0.8, AoA 1.25°
  Tempo stimato: ~18 min (12 compilazione + 6 simulazione)

[1/4] Caricamento configurazione...
  OK — naca0012_euler.cfg caricato
[2/4] Generazione notebook...
  OK — notebook generato
[3/4] Upload su Kaggle...
  OK — notebook caricato e avviato!
[4/4] Attesa completamento...
  [  0.0 min] Stato: queued
  [  0.5 min] Stato: running
  [ 17.3 min] Stato: complete

  Completato in 17.3 minuti!

  Download risultati in ./results/...
  5 file scaricati:
    convergence.png                                   45.2 KB
    history.csv                                       12.8 KB
    pressure_distribution.png                         38.1 KB
    surface_flow.csv                                  89.3 KB
    simulation.cfg                                     1.2 KB

========================================================
  SIMULAZIONE COMPLETATA!
  Risultati in: ./results/
========================================================
```

### 7. Visualizza i risultati

I grafici PNG sono pronti in `./results/`. Per un'analisi più approfondita:
- **ParaView** (gratuito): apri i file `.vtk` per visualizzazione 3D
- **Python**: carica i `.csv` con pandas per analisi custom

---

## Capire i File di Configurazione SU2

I file `.cfg` controllano tutti i parametri della simulazione. Ecco i più importanti:

### Tipo di solver
```
SOLVER= EULER              % Inviscido (niente attrito)
SOLVER= NAVIER_STOKES      % Viscoso laminare
SOLVER= RANS               % Viscoso turbolento
```

### Condizioni di flusso
```
MACH_NUMBER= 0.8           % Numero di Mach (0.8 = transonico)
AOA= 1.25                  % Angolo d'attacco in gradi
FREESTREAM_PRESSURE= 101325.0    % Pressione [Pa]
FREESTREAM_TEMPERATURE= 273.15   % Temperatura [K]
```

### Convergenza
```
ITER= 500                  % Numero massimo iterazioni
CFL_NUMBER= 1000.0         % Courant-Friedrichs-Lewy (stabilità)
CONV_RESIDUAL_MINVAL= -8   % Convergenza a 10^-8
```

### Mesh
```
MESH_FILENAME= mesh_NACA0012_inv.su2   % File della griglia
```

### Output
```
OUTPUT_FORMAT= PARAVIEW     % Formato (PARAVIEW o TECPLOT)
TABULAR_FORMAT= CSV         % Formato tabelle (CSV o TAB)
```

---

## Come creare una simulazione personalizzata

1. Copia un file `.cfg` esistente da `configs/`
2. Modifica i parametri (Mach, AoA, mesh, etc.)
3. Aggiungi il caso in `run.py` nella sezione `AVAILABLE_CASES`
4. Metti il file mesh `.su2` nella directory `configs/` o assicurati che sia disponibile nei TestCases di SU2
5. Lancia: `python run.py --case tuo_caso`

---

## Parallelismo su Kaggle

SU2 supporta due livelli di parallelismo:

### OpenMP (default, automatico)
Usa tutti i core CPU disponibili (4 su Kaggle). Non serve configurare nulla.

### MPI (per simulazioni grandi)
```bash
python run.py --case naca0012_euler --mpi 4
```
Lancia 4 processi MPI. Utile per mesh grandi o simulazioni 3D.

---

## Limiti e Note

- **Tempo compilazione:** La prima esecuzione compila SU2 (~12 min). Non c'è modo di evitarlo su Kaggle perché ogni sessione parte da zero.
- **Niente GPU per SU2:** Il solver non ha supporto CUDA nativo. La GPU Kaggle è utile solo per post-processing.
- **Mesh grandi:** La RAM di Kaggle (30 GB) limita le mesh a circa 5-10 milioni di celle.
- **Sessione max 12 ore:** Per simulazioni lunghe, salva i restart e riparti.
