# SU2 su Kaggle — Simulazioni CFD Gratuite via API

> Compila ed esegui il solver CFD **SU2** su Kaggle sfruttando risorse cloud gratuite.
> Tutto avviene via **Kaggle API token** — nessuna interazione manuale col browser dopo il setup.

---

## Prerequisiti

- Python 3.8+
- Un account Kaggle gratuito (vedi Step 1)

---

## Setup Completo (una volta sola)

### Step 1 — Crea un account Kaggle

1. Vai su **https://www.kaggle.com/account/login?phase=startRegisterTab**
2. Registrati con Google o email (gratuito, niente carta di credito)
3. Conferma l'email se richiesto

### Step 2 — Genera il tuo API Token

1. Accedi a **https://www.kaggle.com/settings**
2. Scorri fino alla sezione **"API"**
3. Clicca **"Create New Token"**
4. Il browser scarica un file `kaggle.json` — **non perderlo!**

Il file contiene:
```json
{"username":"tuo_username","key":"una_chiave_esadecimale"}
```

### Step 3 — Clona questo repo e lancia il setup

```bash
git clone https://github.com/lucadidomenicodopehubs/SU2.git
cd SU2
python setup.py
```

Lo script `setup.py`:
- Installa la libreria `kaggle` se mancante
- Ti chiede il percorso del file `kaggle.json` (o username + key manualmente)
- Configura le credenziali in `~/.kaggle/kaggle.json` con i permessi corretti
- Verifica la connessione alle API Kaggle
- Conferma che tutto funziona

---

## Utilizzo

### Lancia una simulazione CFD

```bash
python run.py
```

Il comando:
1. Crea un notebook Kaggle dal template
2. Lo carica via API sul tuo account
3. Lo avvia in esecuzione remota
4. Monitora lo stato fino al completamento
5. Scarica automaticamente i risultati in `./results/`

### Opzioni

```bash
# Simulazione specifica (default: naca0012_euler)
python run.py --case naca0012_euler
python run.py --case flat_plate_laminar
python run.py --case channel_bump

# Usa più core / MPI
python run.py --case naca0012_euler --mpi 4

# Solo upload senza attendere i risultati
python run.py --case naca0012_euler --no-wait

# Scarica risultati di un run precedente
python run.py --download-only
```

### Casi disponibili

| Caso | Tipo | Tempo stimato | Descrizione |
|------|------|--------------|-------------|
| `naca0012_euler` | 2D Inviscido | ~18 min | Profilo NACA 0012, Mach 0.8 |
| `flat_plate_laminar` | 2D Laminare | ~15 min | Lastra piana, validazione Blasius |
| `channel_bump` | 2D Interno | ~15 min | Flusso in canale con bump |

> I tempi includono ~12 min di compilazione SU2 + tempo simulazione.

---

## Cosa succede dietro le quinte

```
Il tuo PC                          Kaggle Cloud
─────────                          ────────────
run.py                    ──API──▶ Crea notebook
  │                                    │
  │ polling stato...                   ▼
  │                              apt-get + meson
  │                              git clone SU2
  │                              compilazione (~12 min)
  │                              SU2_CFD config.cfg
  │                              salva risultati
  │                                    │
  ◀──────────── API ──────────────────┘
  │
  ▼
./results/
  ├── history.csv          (convergenza)
  ├── surface_flow.csv     (pressione sul profilo)
  ├── flow.vtk             (campo completo)
  └── convergence.png      (grafico)
```

---

## Risorse Kaggle Gratuite

| Risorsa | Valore |
|---------|--------|
| CPU | 4 core |
| RAM | 30 GB |
| Disco | ~70 GB temporanei |
| Sessione max | 12 ore (CPU) / 9 ore (GPU) |
| Quota GPU | 30 ore/settimana |
| Internet | Attivo (serve per scaricare SU2) |

---

## Struttura Repository

```
SU2/
├── setup.py              # Setup credenziali Kaggle (una volta)
├── run.py                # Lancia simulazioni su Kaggle
├── notebooks/
│   └── su2_template.ipynb   # Template notebook (non modificare)
├── configs/
│   ├── naca0012_euler.cfg
│   ├── flat_plate_laminar.cfg
│   └── channel_bump.cfg
├── docs/
│   ├── GUIDA_COMPLETA.md
│   └── TROUBLESHOOTING.md
└── results/              # Risultati scaricati (gitignored)
```

---

## Troubleshooting

| Problema | Soluzione |
|----------|----------|
| `kaggle: command not found` | Rilancia `python setup.py` |
| `403 Forbidden` | Il token API è scaduto — rigenera da kaggle.com/settings |
| `Kernel timed out` | La sessione ha superato 12h — riduci le iterazioni nel .cfg |
| Compilazione fallisce | Apri un issue con il log di errore |

---

## Licenza

MIT (questo repository). SU2 è LGPL-2.1.

## Credits

- [SU2](https://github.com/su2code/SU2) — Stanford University
- [Kaggle API](https://github.com/Kaggle/kaggle-api) — Google
