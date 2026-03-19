# Troubleshooting

## Problemi Setup

### `pip: command not found`
Usa `python3 -m pip` al posto di `pip`:
```bash
python3 setup.py
python3 run.py
```

### `kaggle.json` — permessi errati
```
Your Kaggle API key is readable by other users on this system
```
Lo script `setup.py` risolve questo automaticamente. Se persiste:
```bash
chmod 600 ~/.kaggle/kaggle.json
```

### `401 Unauthorized`
Il token API è scaduto o errato. Soluzione:
1. Vai su https://www.kaggle.com/settings
2. Nella sezione API, clicca "Expire Token" (se presente)
3. Clicca "Create New Token"
4. Rilancia `python setup.py` col nuovo file

---

## Problemi Esecuzione

### `Kernel timed out` / sessione scaduta
La simulazione ha superato il limite di 12 ore. Soluzioni:
- Riduci `ITER` nel file `.cfg` (es. da 500 a 250)
- Usa una mesh più piccola
- Usa MPI: `python run.py --mpi 4`

### Compilazione SU2 fallisce su Kaggle
Possibili cause:
- **Memoria insufficiente:** La compilazione usa ~8 GB RAM. Se usi GPU, la RAM disponibile potrebbe essere minore.
- **Timeout durante git clone:** Rete Kaggle lenta. Riprova.
- **Versione SU2 non trovata:** Verifica che il tag esista su https://github.com/su2code/SU2/releases

### Simulazione diverge (NaN nei residui)
- Riduci `CFL_NUMBER` (es. da 1000 a 10)
- Controlla che la mesh sia compatibile col tipo di solver
- Verifica le condizioni al contorno nel `.cfg`

### Nessun file di output
- Controlla che `MESH_FILENAME` nel `.cfg` corrisponda a un file mesh reale
- Verifica che i marker nel `.cfg` corrispondano a quelli nella mesh

---

## Problemi Download Risultati

### `404 Not Found` durante download
Il notebook non ha ancora prodotto output. Attendi che lo stato sia "complete":
```bash
# Controlla stato manualmente
kaggle kernels status <username>/su2-cfd-naca0012-euler
```

### Risultati vuoti
La simulazione potrebbe essere fallita silenziosamente. Controlla il log:
```bash
kaggle kernels output <username>/su2-cfd-naca0012-euler -p ./debug
```
Cerca messaggi di errore nei file scaricati.

---

## Problemi Comuni con SU2

### `Mesh file not found`
Il notebook cerca la mesh nei TestCases di SU2. Se usi una mesh personalizzata, devi:
1. Caricarla come Kaggle Dataset
2. Referenziarla nel notebook

### `ERROR: Marker not found`
I nomi dei marker nel `.cfg` devono corrispondere esattamente a quelli nella mesh `.su2`. Apri il file mesh e cerca le righe `MARKER_TAG=`.

### Risultati non fisici
- Verifica che Mach, pressione e temperatura siano coerenti
- Per flussi viscosi, controlla il numero di Reynolds
- Verifica che la mesh sia sufficientemente raffinata nelle regioni critiche
