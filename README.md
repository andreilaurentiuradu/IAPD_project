# Predictia performantei ofensive a jucatorilor

Proiect IAPD realizat de Andrei-Laurentiu Radu.

Pentru fiecare jucator care intra pe teren vrem sa estimam, folosind doar informatii disponibile inainte de meci, daca va marca, va da un assist sau va avea cel putin un sut pe poarta. Fiecare rand din date corespunde unui jucator si unui meci in care acesta a jucat, iar tinta este 1 daca apare cel putin unul dintre aceste evenimente. Am ales o tinta simpla, usor de verificat, care nu acopera totusi pasele decisive fara assist sau ocaziile create.

## Date

Sursa principala este FBref. Notebookul `extraction/data_scraper.ipynb` parcurge programul sezonului 2023/24 pentru Premier League, La Liga, Ligue 1, Bundesliga, Serie A, Champions League, Europa League si Conference League si descarca raportul fiecaruia dintre cele 2.163 de meciuri. Rezulta 66.731 de randuri cu 30 de coloane, salvate in `data/raw/fbref/`.

Ca sursa auxiliara folosim profilurile si istoricul de absente Transfermarkt din [compilatia publica a utilizatorului salimt](https://github.com/salimt/football-datasets). Jucatorii sunt legati de FBref prin potrivirea numelor, care acopera 85,5% din randuri. Din aceste date pastram doar 4 indicatori de absenta. Cand am reantrenat modelul fara ei, AP pe test a ramas 0,534, deci rezultatele nu depind de aceasta sursa.

Setul final de modelare are 62.439 de randuri si 420 de caracteristici, acopera 220 de zile de meci si se afla in `data/processed/model_dataset.csv.gz`.

## Rezultate

Am comparat cinci modele: un model de referinta care prezice mereu rata medie, regresia logistica, Random Forest, Extra Trees si HistGradientBoosting. Evaluarea respecta ordinea cronologica, cu patru ferestre de validare si un test final intre 17 aprilie si 2 iunie 2024, parcurs in cinci blocuri. HistGradientBoosting a avut cel mai bun scor in validare si a obtinut pe test AP 0,534, fata de 0,267 pentru modelul de referinta. Recall este 0,721, precision 0,427, F1 0,537, iar ROC AUC 0,754. Analiza erorilor arata ca modelul greseste mai ales prin alarme false si ca probabilitatile lui sunt in general prea mari.

## Structura

* `extraction/` contine notebookul de colectare si preprocesare a datelor.
* `analysis/` contine notebookul de modelare, scriptul `run_modeling.py`, care il ruleaza din terminal, si `error_analysis.py`, care genereaza analiza erorilor.
* `data/raw/` contine datele brute FBref si Transfermarkt, iar `data/processed/` setul final si rezultatele.
* `docs/` contine prezentarea din Faza 1, raportul final in format Word si PDF si documentatia tehnica.
* `Description.txt` descrie tema, iar `requirements.txt` listeaza pachetele necesare.

## Rulare

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python analysis/run_modeling.py
```

Ultima comanda reface modelarea, analiza erorilor si ablatia in aproximativ 5 minute. Rezultatele sunt deterministe, pentru ca toate modelele folosesc `random_state=42`. Datele brute sunt deja incluse, asa ca extragerea nu trebuie refacuta. Daca este nevoie, se ruleaza `extraction/data_scraper.ipynb`, iar prima rulare dureaza cateva ore din cauza pauzelor dintre cereri. Cand `data/processed/test_predictions.csv` exista deja, rapoartele de erori se pot regenera separat cu `python analysis/error_analysis.py`.

Notebookul `analysis/player_performance_modeling.ipynb` poate fi rulat si interactiv, cu kernelul din `.venv`.

## Livrabile

* Descrierea temei (Faza 0): [Description.txt](Description.txt)
* Prezentarea intermediara (Faza 1): [docs/phase1_iapd.pptx](docs/phase1_iapd.pptx)
* Raportul final (Faza 2): [PDF](docs/final_report.pdf) si [Word](docs/final_report.docx)
* Documentatia tehnica: [docs/README.md](docs/README.md)

## Cerintele cursului

Setul de date este extras in cadrul proiectului din surse online si depaseste pragul de 1.000 de randuri si 10 caracteristici. In Faza 1 am propus regresia logistica si Random Forest ca modele de baza, iar in varianta finala am comparat cinci modele. Explorarea datelor se afla in sectiunea 3 a notebookului de modelare si in notebookul de extragere, comparatia modelelor in sectiunile 6 si 7, iar analiza erorilor in sectiunea 8 si in `analysis/error_analysis.py`. Raportul final are 10 pagini si urmeaza structura unui articol stiintific, de la rezumat pana la bibliografie.
