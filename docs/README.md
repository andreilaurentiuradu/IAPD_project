# IAPD — Predicția performanței ofensive a jucătorilor

Proiectul analizează aparițiile jucătorilor în meciuri de fotbal și estimează dacă un jucător va avea cel puțin o contribuție ofensivă. Fluxul folosește statistici FBref, istoricul absențelor Transfermarkt și validare cronologică.

## Fișierele proiectului

```text
.
├── data/
│   ├── raw/
│   │   ├── fbref/
│   │   │   └── fbref_player_match_stats.csv
│   │   └── transfermarkt/
│   │       ├── player_injuries.csv
│   │       ├── player_profiles.csv
│   │       └── transfermarkt_player_injury_histories.csv
│   ├── processed/
│   │   ├── competition_metrics.csv
│   │   ├── model_comparison.csv
│   │   ├── test_predictions.csv
│   │   ├── walk_forward_daily_summary.csv
│   │   └── walk_forward_fold_metrics.csv
│   └── cache/                         # cache local, ignorat de Git
├── docs/
│   ├── README.md
│   └── phase1_iapd.pptx               # document de prezentare; nu este folosit la modelare
├── extraction/
│   └── data_scraper.ipynb
├── notebooks/
│   └── player_performance_modeling.ipynb
├── Description.txt
├── requirements.txt
└── README.md
```

### Rolul fișierelor

- `extraction/data_scraper.ipynb` descarcă și pregătește statisticile FBref și fișierele Transfermarkt. Rulează-l când vrei să refaci sau să actualizezi datele brute.
- `notebooks/player_performance_modeling.ipynb` citește fișierele din `data/raw/`, construiește caracteristicile pre-meci, compară modelele și scrie rezultatele în `data/processed/`.
- `data/processed/test_predictions.csv` conține predicții individuale pentru fiecare apariție jucător–meci din perioada de test.
- `data/processed/walk_forward_daily_summary.csv` grupează rezultatele și probabilitățile selectate pe zile de meci.
- `data/processed/model_comparison.csv` conține mediile de validare și metricile testului final pentru fiecare model.
- `data/processed/walk_forward_fold_metrics.csv` păstrează metricile fiecărui model pentru fiecare fold cronologic de validare.
- `data/processed/competition_metrics.csv` prezintă rezultatele modelului selectat, grupate pe competiție.

Fișierele din `data/processed/` sunt rezultate derivate și pot fi regenerate prin rularea notebookului de modelare. Cache-ul local nu este necesar pentru antrenare dacă fișierele brute există deja.

## Date și perioadă

### FBref

`data/raw/fbref/fbref_player_match_stats.csv` are **66.731 de rânduri**, **30 de coloane**, **2.163 de meciuri**, **4.118 nume de jucători**, **159 de echipe** și **8 competiții**. Acoperă sezonul **2023/24**, între **11 august 2023 și 2 iunie 2024**: Premier League, La Liga, Ligue 1, Bundesliga, Serie A, Champions League, Europa League și Conference League.

Un rând brut corespunde statisticilor unui jucător într-un meci. `game_id` identifică meciul; `league` identifică competiția; `team` identifică echipa jucătorului. Statisticile sportive includ minute, goluri, assisturi, șuturi, șuturi pe poartă, centrări și cartonașe.

### Transfermarkt

Fișierele provin din repository-ul public [football-datasets](https://github.com/salimt/football-datasets) și conțin:

- `player_injuries.csv`: **143.195 de rânduri**, câmpuri despre intervalul și motivul absenței;
- `player_profiles.csv`: **92.671 de profiluri**, inclusiv ID-uri, nume și aliasuri;
- `transfermarkt_player_injury_histories.csv`: **143.195 de rânduri**, istoricul absențelor îmbogățit cu informații de profil.

Potrivirea prin nume și aliasuri acoperă 85,5% dintre aparițiile FBref. Istoricul jucătorului folosește ID-ul Transfermarkt când există; pentru cazurile fără ID, cheia de rezervă include numele, naționalitatea, competiția și echipa, pentru a reduce amestecarea omonimelor. Indicatorii medicali folosesc doar evenimente datate înaintea meciului. În datele curente, 0,36% dintre apariții au o absență Transfermarkt raportată ca activă anterior meciului. Faptul că nu apare o absență în sursă nu confirmă că jucătorul era apt.

## Ținta, relații și caracteristici

### Ce prezice modelul

Ținta este `high_offensive_performance`:

- `1` dacă jucătorul înscrie **sau** oferă assist **sau** are cel puțin un șut pe poartă în acel meci;
- `0` dacă nu se întâmplă niciuna dintre acestea.

Ținta pozitivă apare în aproximativ **26,7%** dintre aparițiile utilizabile. Modelul prezice performanța pentru jucătorii cu minute jucate în înregistrările FBref. Nu prezice lotul complet, primul unsprezece sau probabilitatea ca un jucător să intre pe teren.

### Cum se leagă datele

- `game_id` și `team` identifică cele două echipe ale unui meci; din această pereche se deduce `opponent`.
- `league` păstrează contextul competiției, iar echipa și adversarul sunt incluse și ca variabile categoriale.
- Profilurile Transfermarkt leagă numele FBref de ID-uri; intervalele de absență sunt transformate în indicatori valabili înainte de data meciului.
- Statisticile echipei și ale adversarului se agregă la nivel de meci. Caracteristicile de formă folosesc numai zile anterioare, pentru a nu include rezultatul meciului prezis.

### Caracteristici pre-meci

Notebookul construiește **420 de caracteristici pre-meci** pentru setul actual. Numărul poate varia dacă se schimbă echipele sau datele categoriale. Principalele grupuri sunt:

- **Istoricul jucătorului:** medii și sume pentru toate aparițiile anterioare; medii pentru ultimele 5, 10 și 20 de apariții; rate per 90 de minute pentru goluri, assisturi și șuturi pe poartă; rata istorică a țintei pozitive.
- **Disponibilitate și ritm:** media minutelor jucate anterior (`expected_minutes_pre_match`), zilele de la ultima apariție și vârsta.
- **Forma echipei și a adversarului:** medii anterioare pentru goluri și șuturi pe poartă create și primite, calculate pe ultimele 5, 10 și 20 de zile de joc relevante și pe istoricul disponibil.
- **Contextul meciului:** competiție, echipă, adversar și indicatori Transfermarkt precum existența unui profil potrivit, absențe raportate active înainte de meci, numărul absențelor raportate în ultimele 365 de zile și timpul de la ultima absență încheiată.

Pentru statisticile jucătorului, `shift(1)` exclude apariția prezisă din toate mediile și sumele. În cazul formei echipei, meciurile din aceeași zi sunt grupate, iar valorile zilei curente nu intră în caracteristici.

## Modele

| Model | Rol în comparație |
|---|---|
| Baseline de prevalență | Reper simplu bazat pe frecvența clasei; verifică dacă modelele învață un semnal util. |
| Regresie logistică | Model liniar, cu imputarea valorilor lipsă și standardizarea caracteristicilor. |
| Random Forest | Ansamblu de arbori care poate surprinde praguri și interacțiuni neliniare. |
| Extra Trees | Ansamblu de arbori cu alegeri mai aleatorii ale pragurilor. |
| HistGradientBoosting | Arbori adăugați succesiv pentru a corecta erorile modelelor anterioare. |

Modelele de clasificare folosesc ponderare pentru dezechilibrul claselor. Selecția modelului folosește **average precision medie în validarea cronologică**. Pentru modelele antrenate, pragul etichetei 0/1 se alege din predicțiile out-of-fold ale perioadei de dezvoltare, maximizând F1; baseline-ul păstrează pragul 0,50. Testul final nu este folosit pentru alegerea modelului sau a pragului.

## Perioade și volume folosite

După filtrarea aparițiilor fără minute, eliminarea unui rând duplicat pentru același jucător–echipă–meci și calcularea istoricului pre-meci, rămân **62.439 de rânduri utilizabile** și **220 de zile distincte**: **52.943** pentru dezvoltare și **9.496** pentru testul final.

| Set | Perioadă | Zile | Rânduri jucător–meci |
|---|---|---:|---:|
| Dezvoltare | 18 aug. 2023 – 16 apr. 2024 | 176 | 52.943 |
| Test final | 17 apr. 2024 – 2 iun. 2024 | 44 | 9.496 |

Dezvoltarea folosește 4 fold-uri cu fereastră expansivă: fiecare fold antrenează pe zilele anterioare și validează pe un interval ulterior. Meciurile din aceeași zi rămân împreună.

| Fold | Perioada de antrenare | Perioada de validare |
|---:|---|---|
| 1 | 18 aug. – 21 oct. 2023 | 22 oct. – 9 dec. 2023 |
| 2 | 18 aug. – 9 dec. 2023 | 10 dec. 2023 – 20 ian. 2024 |
| 3 | 18 aug. 2023 – 20 ian. 2024 | 21 ian. – 1 mar. 2024 |
| 4 | 18 aug. 2023 – 1 mar. 2024 | 2 mar. – 16 apr. 2024 |

Testul final se parcurge în 5 blocuri consecutive. La începutul fiecărui bloc, modelele se reantrenează cu toate datele cunoscute până în ziua anterioară; după încheierea unui bloc, rezultatele lui intră în istoricul pentru următorul.

| Bloc | Perioadă prezisă | Rânduri test |
|---:|---|---:|
| 1 | 17–25 apr. 2024 | 1.986 |
| 2 | 26 apr. – 4 mai 2024 | 2.466 |
| 3 | 5–13 mai 2024 | 2.271 |
| 4 | 14–23 mai 2024 | 2.020 |
| 5 | 24 mai – 2 iun. 2024 | 753 |

## Metrici și rezultate curente

`model_comparison.csv` arată average precision medie pe cele 4 fold-uri și average precision pe testul final:

| Model | AP medie în validare | AP test final | Prag 0/1 | Selectat |
|---|---:|---:|---:|:---:|
| HistGradientBoosting | 0,499 | 0,534 | 0,47 | Da |
| Extra Trees | 0,497 | 0,521 | 0,41 | Nu |
| Random Forest | 0,495 | 0,523 | 0,42 | Nu |
| Regresie logistică | 0,489 | 0,527 | 0,48 | Nu |
| Baseline de prevalență | 0,267 | 0,267 | 0,50 | Nu |

Pentru HistGradientBoosting pe testul final, scorurile sunt: **accuracy 0,665**, **precision 0,427**, **recall 0,721**, **F1 0,537**, **ROC AUC 0,754** și **average precision 0,534**. Pragul ales din dezvoltare este 0,47.

- **Accuracy:** proporția tuturor etichetelor prezise corect.
- **Precision:** proporția predicțiilor pozitive care au fost pozitive în realitate.
- **Recall:** proporția aparițiilor pozitive reale pe care modelul le identifică.
- **F1:** echilibrul dintre precision și recall.
- **ROC AUC:** cât de bine ordonează modelul cazurile pozitive înaintea celor negative, pentru praguri diferite.
- **Average precision (AP):** sumar al curbei precision–recall; este criteriul de selecție deoarece clasa pozitivă este minoritară.

Baseline-ul are accuracy **0,731**, dar recall și F1 egale cu zero: prezicând mereu clasa majoritară obține multe răspunsuri corecte fără să detecteze apariții pozitive. De aceea, accuracy nu trebuie interpretată singură.

## Limitări și interpretare

- Ținta reunește golurile, assisturile și șuturile pe poartă într-o singură etichetă. Nu surprinde toate formele de creație ofensivă, precum pasele-cheie, progresia mingii sau ocaziile create.
- Adversarul este reprezentat prin identitatea echipei și forma sa istorică la goluri și șuturi pe poartă primite. Aceste caracteristici nu surprind complet forța defensivă; nu includ, de exemplu, xG/xGA, pressingul sau componența apărării.
- `expected_minutes_pre_match` este media minutelor jucate anterior. Nu folosește primul unsprezece confirmat și nu estimează separat probabilitatea ca jucătorul să intre pe teren.
- FBref conține aici doar jucătorii cu minute jucate. Predicția este condiționată de apariția jucătorului și nu acoperă lotul complet ori lista jucătorilor care vor fi selectați.
- Transfermarkt conține absențe raportate, nu fișe medicale complete. Potrivirea acoperă 85,5% dintre aparițiile FBref, iar lipsa unui raport nu confirmă că jucătorul era apt. Fișierele nu oferă momentul publicării raportului, deci nu se poate confirma că informația era disponibilă public înaintea meciului.
- Setul acoperă numai sezonul 2023/24. Testarea este cronologică, dar are loc în același sezon; generalizarea la alt sezon sau la alte competiții nu a fost măsurată.
- Predicțiile din fișierele procesate sunt evaluări retrospective pentru 17 aprilie – 2 iunie 2024, nu prognoze pentru meciuri viitoare.
- Probabilitățile sunt evaluate prin ROC AUC și average precision, dar calibrarea lor nu este verificată separat. Ele sunt scoruri utile pentru compararea aparițiilor, nu garanții că, de exemplu, o valoare de 0,70 corespunde unei frecvențe reale de 70%.

## Rulare

Instalează dependențele din rădăcina proiectului:

```bash
python3 -m pip install -r requirements.txt
```


