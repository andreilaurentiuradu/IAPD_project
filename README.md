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

## Player performance modeling

TODO: completeaza descrierea notebookului de modelare, a predictorilor si a evaluarii dupa stabilizarea si validarea fluxului. Fisierele existente in `data/processed/` trebuie regenerate sau confirmate inainte de a documenta rezultate.
