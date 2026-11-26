# IAPD - Predictia performantei ofensive a jucatorilor

Proiectul pregateste date la nivel de jucator-meci pentru analiza implicarii ofensive in fotbal. Datele sportive FBref din sezonul 2023/24 sunt completate cu istorice publice de absente si profiluri de jucatori din setul football-datasets, bazat pe Transfermarkt.

## Structura proiectului

```text
.
├── data/
│   ├── raw/
│   │   ├── fbref/fbref_player_match_stats.csv
│   │   └── transfermarkt/
│   │       ├── player_injuries.csv
│   │       ├── player_profiles.csv
│   │       └── transfermarkt_player_injury_histories.csv
│   ├── processed/
│   │   ├── competition_metrics.csv
│   │   ├── model_comparison.csv
│   │   └── test_predictions.csv
│   └── cache/                 # fisiere temporare, ignorate de Git
├── docs/
│   └── phase1_iapd.pptx
├── extraction/
│   └── data_scraper.ipynb
├── notebooks/
│   └── player_performance_modeling.ipynb
├── Description.txt
├── requirements.txt
└── README.md
```

## Date disponibile

### FBref

`data/raw/fbref/fbref_player_match_stats.csv` contine 66.731 aparitii jucator-meci, 30 de coloane si 2.163 de meciuri din sezonul 2023/24. Sunt incluse Premier League, La Liga, Ligue 1, Bundesliga, Serie A, Champions League, Europa League si Conference League. Coloanele `league`, `team` si `game_id` identifica competitia, echipa si meciul.

### Transfermarkt

Datele provin din repository-ul public [football-datasets](https://github.com/salimt/football-datasets), cu fisiere bazate pe Transfermarkt. In `data/raw/transfermarkt/` sunt pastrate datele despre accidentari (`player_injuries.csv`, 143.195 de randuri), profilurile (`player_profiles.csv`, 92.671 de randuri) si istoricul imbogatit cu nume din profiluri (`transfermarkt_player_injury_histories.csv`, 143.195 de randuri).

Asocierea dintre jucatori foloseste numele si aliasurile disponibile in profiluri. Potrivirile incerte pot ramane neasociate, iar absenta unui eveniment din sursa nu confirma ca jucatorul era apt.

Fisierele CSV din `data/raw/` sunt pastrate in repository. Paginile si fisierele de cache sunt in `data/cache/` si sunt ignorate de Git.

## Extragerea datelor

Notebookul `extraction/data_scraper.ipynb` extrage statisticile FBref si obtine fisierele Transfermarkt lipsa. Acesta include tabele si grafice descriptive despre volumul datelor pe competitie, contributiile ofensive, suturi si corelatii. Matricea din notebook foloseste Spearman; corelatiile descriu asociatii, nu cauzalitate.

Descarcarile si cache-ul local sunt refolosite la rerulare, iar CSV-urile finale sunt scrise atomic dupa terminarea extragerii. Notebookul detecteaza radacina proiectului, dar este cel mai simplu de rulat din Jupyter deschis pe acest repository.

### Pornire

Instaleaza dependentele din radacina proiectului:

```bash
python3 -m pip install -r requirements.txt
```

Deschide `extraction/data_scraper.ipynb` si ruleaza celulele de sus in jos. Daca un fisier sau o pagina nu exista deja local, notebookul are nevoie de acces la internet pentru a o descarca.

## Modelarea performantei jucatorilor

Notebookul `notebooks/player_performance_modeling.ipynb` construieste o tinta binara pentru fiecare aparitie jucator–meci si foloseste istoricul anterior al jucatorului, inclusiv mediile si ratele per 90 de minute din ultimele 5, 10 si 20 de aparitii si din tot istoricul anterior, forma anterioara a echipei si adversarului, zilele de la ultima aparitie, varsta, competitia si indicatorii Transfermarkt disponibili anterior meciului. Istoricul jucatorului foloseste ID-ul Transfermarkt sau o cheie de rezerva care separa numele dupa nationalitate, competitie si echipa.

Comparatia include un reper bazat pe prevalenta clasei, regresie logistica, Random Forest, Extra Trees si HistGradientBoosting. Selectia modelului foloseste validare cronologica expansiva pe datele anterioare, iar pragul pentru clasa 0/1 este ales din predictiile out-of-fold din dezvoltare pentru a maximiza F1; ultimele 20% dintre zilele de meci sunt evaluate in cinci blocuri walk-forward succesive. Fiecare bloc este prezis folosind rezultatele cunoscute pana in ziua precedenta. Predictiile sunt salvate pentru fiecare aparitie jucator–meci in `data/processed/test_predictions.csv`; seria agregata pe zile se afla in `data/processed/walk_forward_daily_summary.csv`, alaturi de metricile pe model, fold si competitie.

Evaluarea acopera date ulterioare din sezonul 2023/24. Estimeaza performanta jucatorilor pentru care exista minute jucate, nu lotul complet disponibil inaintea meciului sau primul unsprezece confirmat.
