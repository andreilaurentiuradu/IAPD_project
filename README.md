# Predictia performantei ofensive a jucatorilor

Proiect IAPD (UNSTPB, 2026-2027) - Andrei-Laurentiu Radu.

Proiect de analiza a datelor de fotbal la nivel de aparitie jucator-meci. Scopul este estimarea implicarii ofensive a jucatorilor care au intrat pe teren, folosind doar informatii disponibile inaintea meciului.

## Intrebarea proiectului

Pentru fiecare aparitie, modelul estimeaza daca jucatorul va inregistra cel putin un gol, assist sau sut pe poarta. Tinta este binara si reprezinta un indicator operational al implicarii ofensive, nu o masura completa a creatiei sau calitatii jocului.

## Date

- **FBref (sursa principala, extragere proprie):** sezonul 2023/24, cinci ligi interne (Premier League, La Liga, Ligue 1, Bundesliga, Serie A) si Champions League, Europa League, Conference League. Notebookul `extraction/data_scraper.ipynb` parcurge programul competitiilor si extrage raportul fiecaruia dintre cele 2.163 de meciuri. Setul brut are **66.731 randuri** si **30 coloane**.
- **Transfermarkt (sursa auxiliara):** profiluri si istoric de absente din compilatia publica [`football-datasets`](https://github.com/salimt/football-datasets), legate de FBref prin potrivirea numelor (85,5% din aparitii). Sunt folosite doar 4 indicatori de absenta; ablatia din notebookul de modelare arata ca, fara ei, AP pe test ramane 0,534 (diferenta sub 0,001), deci rezultatele nu depind de aceasta sursa.
- **Setul final de modelare:** **62.439 aparitii**, **420 caracteristici pre-meci**, **220 zile distincte**, salvat in `data/processed/model_dataset.csv.gz`.

## Rezultate pe scurt

Cinci modele sunt comparate prin validare cronologica (4 fold-uri) si un test walk-forward in 5 blocuri (17 apr. - 2 iun. 2024). Modelul selectat, **HistGradientBoosting**, obtine pe test **AP 0,534** (baseline 0,267), **ROC AUC 0,754**, **recall 0,721**, **precision 0,427** si **F1 0,537**. Analiza erorilor arata mai multe false positives decat false negatives si probabilitati supraestimate.

## Structura repository-ului

```text
.
|-- extraction/                 # crawling FBref + descarcare Transfermarkt, preprocesare
|   `-- data_scraper.ipynb
|-- analysis/                   # modele ML, evaluare si analiza erorilor
|   |-- player_performance_modeling.ipynb
|   |-- run_modeling.py
|   `-- error_analysis.py
|-- data/
|   |-- raw/                    # date brute (FBref, Transfermarkt)
|   `-- processed/              # setul final de modelare si rezultate
|-- docs/                       # prezentarea Fazei 1, raport final, documentatie
|-- Description.txt             # descrierea temei (Faza 0)
|-- requirements.txt
`-- README.md
```

## Rulare

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt

# Optional: refacerea extragerii (cateva ore la prima rulare; datele brute sunt deja in data/raw/)
#   deschide extraction/data_scraper.ipynb si ruleaza toate celulele

# Modelare, rezultate, analiza erorilor si ablatie (~5 minute)
python analysis/run_modeling.py

# Doar rapoartele de erori, daca data/processed/test_predictions.csv exista deja
python analysis/error_analysis.py
```

Pentru rulare interactiva, deschide `analysis/player_performance_modeling.ipynb` cu kernelul din `.venv` si foloseste *Run All*. Rezultatele sunt deterministe (`random_state=42`).

## Livrabile

| Faza | Livrabil |
|---|---|
| Faza 0 - tema | [Description.txt](Description.txt) |
| Faza 1 - intermediara | [Prezentare (PPTX)](docs/phase1_iapd.pptx) |
| Faza 2 - raport (max. 10 pagini) | [Raport (DOCX)](docs/final_report.docx) \| [PDF](docs/final_report.pdf) |
| Documentatie | [Documentatie tehnica si metodologie](docs/README.md) |

## Corespondenta cu cerintele cursului

| Cerinta | Unde se gaseste |
|---|---|
| Set de date propriu, extras din surse online, 1.000+ randuri, 10+ caracteristici | `extraction/data_scraper.ipynb` -> `data/raw/fbref/` (66.731 randuri, 30 coloane); setul final are 420 caracteristici |
| Analize intentionate si minimum 2 modele de baza | Faza 1: regresie logistica si Random Forest; final: 5 modele, inclusiv baseline de prevalenta |
| EDA | Sectiunea 3 din notebookul de modelare, notebookul de extragere, raport sectiunea 5 |
| Predictii si comparatia modelelor | Sectiunile 6-7 din notebook, `data/processed/model_comparison.csv` |
| Analiza erorilor | Sectiunea 8 din notebook, `analysis/error_analysis.py`, `data/processed/error_*.csv` |
| Raport tip articol (max. 10 pagini) | `docs/final_report.pdf`: Rezumat, Introducere, Lucrari similare, Metodologie, Rezultate, Discutii, Concluzii, Bibliografie |
| Structura GitHub | `extraction/`, `analysis/`, `data/` (raw + processed), `docs/` (prezentarea Fazei 1 + raport Word/PDF) |

Detalii despre campuri, caracteristici, split-ul temporal, rezultate si limitari sunt in [docs/README.md](docs/README.md).
