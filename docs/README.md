# IAPD - Predictia performantei ofensive a jucatorilor

Proiectul analizeaza aparitiile jucatorilor in meciuri de fotbal si estimeaza daca un jucator va avea cel putin o contributie ofensiva. Fluxul foloseste statistici FBref, istoricul absentelor Transfermarkt si validare cronologica.

## Fisierele proiectului

```text
.
|-- README.md
|-- Description.txt
|-- requirements.txt
|-- extraction/
|   `-- data_scraper.ipynb
|-- analysis/
|   |-- player_performance_modeling.ipynb
|   |-- run_modeling.py
|   `-- error_analysis.py
|-- data/
|   |-- raw/
|   |   |-- fbref/fbref_player_match_stats.csv
|   |   `-- transfermarkt/{player_injuries,player_profiles,transfermarkt_player_injury_histories}.csv
|   `-- processed/{model_dataset.csv.gz,model_comparison,test_predictions,walk_forward_*,competition_metrics,error_analysis_*,ablation_transfermarkt}.csv
`-- docs/
    |-- README.md
    |-- phase1_iapd.pptx
    `-- final_report.docx / final_report.pdf
```

### Rolul fisierelor

- `extraction/data_scraper.ipynb` descarca si pregateste statisticile FBref si fisierele Transfermarkt. Ruleaza-l cand vrei sa refaci sau sa actualizezi datele brute.
- `analysis/player_performance_modeling.ipynb` citeste fisierele din `data/raw/`, construieste caracteristicile pre-meci, compara modelele, analizeaza erorile, ruleaza ablatia Transfermarkt si scrie rezultatele in `data/processed/`.
- `analysis/run_modeling.py` ruleaza celulele notebookului in ordine din terminal; notebookul ramane sursa principala a fluxului.
- `analysis/error_analysis.py` genereaza analizele erorilor din predictiile walk-forward.
- `data/processed/model_dataset.csv.gz` este setul final de modelare: 62.439 aparitii, identificatori, tinta si cele 94 de caracteristici numerice pre-meci. Cele 326 de coloane one-hot (competitie, echipa, adversar) se reconstruiesc din `league`, `team` si `opponent`.
- `data/processed/test_predictions.csv` contine predictii individuale pentru fiecare aparitie jucator-meci din perioada de test.
- `data/processed/walk_forward_daily_summary.csv` grupeaza rezultatele si probabilitatile selectate pe zile de meci.
- `data/processed/model_comparison.csv` contine mediile de validare si metricile testului final pentru fiecare model.
- `data/processed/walk_forward_fold_metrics.csv` pastreaza metricile fiecarui model pentru fiecare fold cronologic de validare.
- `data/processed/competition_metrics.csv` prezinta rezultatele modelului selectat, grupate pe competitie.
- `data/processed/error_analysis_overall.csv` rezuma matricea de confuzie si metricile erorilor pentru modelul selectat.
- `data/processed/error_analysis_by_competition.csv` si `error_analysis_by_block.csv` compara erorile pe competitie si in timp.
- `data/processed/error_analysis_probability_bins.csv` compara probabilitatea prezisa cu rata pozitiva observata pe intervale.
- `data/processed/error_cases.csv` listeaza toate aparitiile clasificate gresit, inclusiv tipul erorii si contextul meciului.
- `data/processed/ablation_transfermarkt.csv` compara modelul selectat cu si fara cei 4 indicatori Transfermarkt.

Fisierele din `data/processed/` sunt rezultate derivate si pot fi regenerate prin rularea notebookului de modelare. Cache-ul local nu este necesar pentru antrenare daca fisierele brute exista deja.

## Date si perioada

### FBref

`data/raw/fbref/fbref_player_match_stats.csv` are **66.731 de randuri**, **30 de coloane**, **2.163 de meciuri**, **4.118 nume de jucatori**, **159 de echipe** si **8 competitii**. Acopera sezonul **2023/24**, intre **11 august 2023 si 2 iunie 2024**: Premier League, La Liga, Ligue 1, Bundesliga, Serie A, Champions League, Europa League si Conference League.

Un rand brut corespunde statisticilor unui jucator intr-un meci. `game_id` identifica meciul; `league` identifica competitia; `team` identifica echipa jucatorului. Statisticile sportive includ minute, goluri, assisturi, suturi, suturi pe poarta, centrari si cartonase.

### Transfermarkt

Sursa auxiliara provine din compilatia publica [football-datasets](https://github.com/salimt/football-datasets); setul principal al proiectului ramane cel extras direct din FBref. Fisierele contin:

- `player_injuries.csv`: **143.195 de randuri**, campuri despre intervalul si motivul absentei;
- `player_profiles.csv`: **92.671 de profiluri**, inclusiv ID-uri, nume si aliasuri;
- `transfermarkt_player_injury_histories.csv`: **143.195 de randuri**, istoricul absentelor imbogatit cu informatii de profil.

Potrivirea prin nume si aliasuri acopera 85,5% dintre aparitiile FBref. Istoricul jucatorului foloseste ID-ul Transfermarkt cand exista; pentru cazurile fara ID, cheia de rezerva include numele, nationalitatea, competitia si echipa, pentru a reduce amestecarea omonimelor. Indicatorii medicali folosesc doar evenimente datate inaintea meciului. In datele curente, 0,36% dintre aparitii au o absenta Transfermarkt raportata ca activa anterior meciului. Faptul ca nu apare o absenta in sursa nu confirma ca jucatorul era apt.

**Ablatie.** Fara cei 4 indicatori de absenta (`injury_history_matched`, `reported_absence_active_pre_match`, `reported_absences_last_365d`, `days_since_last_reported_absence_end`), HistGradientBoosting obtine AP medie in validare 0,497 (fata de 0,499) si AP pe test 0,534 (diferenta sub 0,001); ROC AUC pe test este 0,755 fata de 0,754. Rezultatele nu depind deci de sursa auxiliara. ID-ul Transfermarkt ramane folosit doar pentru a separa omonimele in cheia istoricului jucatorului.

## Tinta, relatii si caracteristici

### Ce prezice modelul

Tinta este `high_offensive_performance`:

- `1` daca jucatorul inscrie **sau** ofera assist **sau** are cel putin un sut pe poarta in acel meci;
- `0` daca nu se intampla niciuna dintre acestea.

Tinta pozitiva apare in aproximativ **26,7%** dintre aparitiile utilizabile. Modelul prezice performanta pentru jucatorii cu minute jucate in inregistrarile FBref. Nu prezice lotul complet, primul unsprezece sau probabilitatea ca un jucator sa intre pe teren.

### Cum se leaga datele

- `game_id` si `team` identifica cele doua echipe ale unui meci; din aceasta pereche se deduce `opponent`.
- `league` pastreaza contextul competitiei, iar echipa si adversarul sunt incluse si ca variabile categoriale.
- Profilurile Transfermarkt leaga numele FBref de ID-uri; intervalele de absenta sunt transformate in indicatori valabili inainte de data meciului.
- Statisticile echipei si ale adversarului se agrega la nivel de meci. Caracteristicile de forma folosesc numai zile anterioare, pentru a nu include rezultatul meciului prezis.

### Caracteristici pre-meci

Notebookul construieste **420 de caracteristici pre-meci** pentru setul actual. Numarul poate varia daca se schimba echipele sau datele categoriale. Principalele grupuri sunt:

- **Istoricul jucatorului:** medii si sume pentru toate aparitiile anterioare; medii pentru ultimele 5, 10 si 20 de aparitii; rate per 90 de minute pentru goluri, assisturi si suturi pe poarta; rata istorica a tintei pozitive.
- **Disponibilitate si ritm:** media minutelor jucate anterior (`expected_minutes_pre_match`), zilele de la ultima aparitie si varsta.
- **Forma echipei si a adversarului:** medii anterioare pentru goluri si suturi pe poarta create si primite, calculate pe ultimele 5, 10 si 20 de zile de joc relevante si pe istoricul disponibil.
- **Contextul meciului:** competitie, echipa, adversar si indicatori Transfermarkt precum existenta unui profil potrivit, absente raportate active inainte de meci, numarul absentelor raportate in ultimele 365 de zile si timpul de la ultima absenta incheiata.

Pentru statisticile jucatorului, `shift(1)` exclude aparitia prezisa din toate mediile si sumele. In cazul formei echipei, meciurile din aceeasi zi sunt grupate, iar valorile zilei curente nu intra in caracteristici.

## Modele

| Model | Rol in comparatie |
|---|---|
| Baseline de prevalenta | Reper simplu bazat pe frecventa clasei; verifica daca modelele invata un semnal util. |
| Regresie logistica | Model liniar, cu imputarea valorilor lipsa si standardizarea caracteristicilor. |
| Random Forest | Ansamblu de arbori care poate surprinde praguri si interactiuni neliniare. |
| Extra Trees | Ansamblu de arbori cu alegeri mai aleatorii ale pragurilor. |
| HistGradientBoosting | Arbori adaugati succesiv pentru a corecta erorile modelelor anterioare. |

Modelele de clasificare folosesc ponderare pentru dezechilibrul claselor. Selectia modelului foloseste **average precision medie in validarea cronologica**. Pentru modelele antrenate, pragul etichetei 0/1 se alege din predictiile out-of-fold ale perioadei de dezvoltare, maximizand F1; baseline-ul pastreaza pragul 0,50. Testul final nu este folosit pentru alegerea modelului sau a pragului.

## Analiza erorilor

Analiza foloseste predictiile modelului selectat pe testul walk-forward, fara sa antreneze sau sa aleaga pragul pe acele rezultate. Raportul general si gruparile pe competitie si bloc temporal includ TP/TN/FP/FN, rata totala de eroare, false-positive rate, false-negative rate, accuracy, precision, recall, F1, ROC AUC si average precision. Intervalele de probabilitate compara probabilitatea medie cu rata pozitiva observata. Cazurile gresite sunt separate in false positive si false negative si ordonate dupa probabilitatea prezisa. Notebookul afiseaza matricea de confuzie, curba de calibrare pe intervale si ratele false-positive / false-negative pe competitie.

Pe test, la pragul 0,47: 1.842 TP, 4.474 TN, 2.468 FP si 712 FN. Modelul prezice pozitiv 4.310 aparitii, fata de 2.554 pozitive reale, deci pragul favorizeaza recall-ul. In toate cele 10 intervale de probabilitate rata observata este sub probabilitatea medie prezisa (probabilitati supraestimate). Competitiile UEFA au cele mai mari rate false-positive, dar si cele mai mici esantioane.

## Perioade si volume folosite

Dupa filtrarea aparitiilor fara minute, eliminarea unui rand duplicat pentru acelasi jucator-echipa-meci si calcularea istoricului pre-meci, raman **62.439 de randuri utilizabile** si **220 de zile distincte**: **52.943** pentru dezvoltare si **9.496** pentru testul final.

| Set | Perioada | Zile | Randuri jucator-meci |
|---|---|---:|---:|
| Dezvoltare | 18 aug. 2023 - 16 apr. 2024 | 176 | 52.943 |
| Test final | 17 apr. 2024 - 2 iun. 2024 | 44 | 9.496 |

Dezvoltarea foloseste 4 fold-uri cu fereastra expansiva: fiecare fold antreneaza pe zilele anterioare si valideaza pe un interval ulterior. Meciurile din aceeasi zi raman impreuna.

| Fold | Perioada de antrenare | Perioada de validare |
|---:|---|---|
| 1 | 18 aug. - 21 oct. 2023 | 22 oct. - 9 dec. 2023 |
| 2 | 18 aug. - 9 dec. 2023 | 10 dec. 2023 - 20 ian. 2024 |
| 3 | 18 aug. 2023 - 20 ian. 2024 | 21 ian. - 1 mar. 2024 |
| 4 | 18 aug. 2023 - 1 mar. 2024 | 2 mar. - 16 apr. 2024 |

Testul final se parcurge in 5 blocuri consecutive. La inceputul fiecarui bloc, modelele se reantreneaza cu toate datele cunoscute pana in ziua anterioara; dupa incheierea unui bloc, rezultatele lui intra in istoricul pentru urmatorul.

| Bloc | Perioada prezisa | Randuri test |
|---:|---|---:|
| 1 | 17-25 apr. 2024 | 1.986 |
| 2 | 26 apr. - 4 mai 2024 | 2.466 |
| 3 | 5-13 mai 2024 | 2.271 |
| 4 | 14-23 mai 2024 | 2.020 |
| 5 | 24 mai - 2 iun. 2024 | 753 |

## Metrici si rezultate curente

`model_comparison.csv` arata average precision medie pe cele 4 fold-uri si average precision pe testul final:

| Model | AP medie in validare | AP test final | Prag 0/1 | Selectat |
|---|---:|---:|---:|:---:|
| HistGradientBoosting | 0,499 | 0,534 | 0,47 | Da |
| Extra Trees | 0,497 | 0,521 | 0,41 | Nu |
| Random Forest | 0,495 | 0,523 | 0,42 | Nu |
| Regresie logistica | 0,489 | 0,527 | 0,48 | Nu |
| Baseline de prevalenta | 0,267 | 0,267 | 0,50 | Nu |

Pentru HistGradientBoosting pe testul final, scorurile sunt: **accuracy 0,665**, **precision 0,427**, **recall 0,721**, **F1 0,537**, **ROC AUC 0,754** si **average precision 0,534**. Pragul ales din dezvoltare este 0,47.

- **Accuracy:** proportia tuturor etichetelor prezise corect.
- **Precision:** proportia predictiilor pozitive care au fost pozitive in realitate.
- **Recall:** proportia aparitiilor pozitive reale pe care modelul le identifica.
- **F1:** echilibrul dintre precision si recall.
- **ROC AUC:** cat de bine ordoneaza modelul cazurile pozitive inaintea celor negative, pentru praguri diferite.
- **Average precision (AP):** sumar al curbei precision-recall; este criteriul de selectie deoarece clasa pozitiva este minoritara.

Baseline-ul are accuracy **0,731**, dar recall si F1 egale cu zero: prezicand mereu clasa majoritara obtine multe raspunsuri corecte fara sa detecteze aparitii pozitive. De aceea, accuracy nu trebuie interpretata singura.

## Limitari si interpretare

- Tinta reuneste golurile, assisturile si suturile pe poarta intr-o singura eticheta. Nu surprinde toate formele de creatie ofensiva, precum pasele-cheie, progresia mingii sau ocaziile create.
- Adversarul este reprezentat prin identitatea echipei si forma sa istorica la goluri si suturi pe poarta primite. Aceste caracteristici nu surprind complet forta defensiva; nu includ, de exemplu, xG/xGA, pressingul sau componenta apararii.
- `expected_minutes_pre_match` este media minutelor jucate anterior. Nu foloseste primul unsprezece confirmat si nu estimeaza separat probabilitatea ca jucatorul sa intre pe teren.
- FBref contine aici doar jucatorii cu minute jucate. Predictia este conditionata de aparitia jucatorului si nu acopera lotul complet ori lista jucatorilor care vor fi selectati.
- Transfermarkt contine absente raportate, nu fise medicale complete. Potrivirea acopera 85,5% dintre aparitiile FBref, iar lipsa unui raport nu confirma ca jucatorul era apt. Fisierele nu ofera momentul publicarii raportului, deci nu se poate confirma ca informatia era disponibila public inaintea meciului.
- Setul acopera numai sezonul 2023/24. Testarea este cronologica, dar are loc in acelasi sezon; generalizarea la alt sezon sau la alte competitii nu a fost masurata.
- Predictiile din fisierele procesate sunt evaluari retrospective pentru 17 aprilie - 2 iunie 2024, nu prognoze pentru meciuri viitoare.
- Probabilitatile sunt evaluate prin ROC AUC si average precision, dar calibrarea lor nu este verificata separat. Ele sunt scoruri utile pentru compararea aparitiilor, nu garantii ca, de exemplu, o valoare de 0,70 corespunde unei frecvente reale de 70%.

## Rulare

Instaleaza dependentele din radacina proiectului:

```bash
python3 -m pip install -r requirements.txt
```

Pentru a rula modelarea, analiza erorilor si ablatia cap-coada (aproximativ 5 minute), din radacina proiectului:

```bash
python analysis/run_modeling.py
```

Daca predictiile exista deja si vrei sa refaci doar rapoartele de erori:

```bash
python analysis/error_analysis.py
```

Pentru executie interactiva, deschide `analysis/player_performance_modeling.ipynb` cu kernelul din `.venv` si ruleaza toate celulele in ordine. Rezultatele sunt deterministe (`random_state=42`).

Refacerea extragerii (`extraction/data_scraper.ipynb`) nu este necesara pentru modelare. Prima rulare completa dureaza cateva ore, deoarece `soccerdata` citeste FBref printr-un browser Chrome automatizat, cu o pauza de ~7 secunde intre cereri; paginile raman in `data/cache/` (ignorat de git).




## Livrabile si cerinte pe faze

- **Faza 0:** scopul, descrierea proiectului si sursele sunt documentate in `README.md`, `Description.txt` si in acest document.
- **Faza 1:** set extras din surse online, cu 66.731 randuri brute si 30 de coloane (prag: 1.000+ randuri, 10+ caracteristici); colectarea, descriptivele, EDA si doua metode planificate (regresie logistica, Random Forest) sunt prezentate in `docs/phase1_iapd.pptx`.
- **Faza 2:** EDA, comparatia a cinci modele, rezultate temporale, analiza erorilor si ablatia sunt in notebook, CSV-urile procesate si raport. Livrabile: `docs/final_report.docx` si `docs/final_report.pdf` (structura de articol, maximum 10 pagini).
- **Structura GitHub:** crawling/preprocesare in `extraction/`, modelare in `analysis/`, date brute si setul final in `data/`, prezentarea Fazei 1 si raportul in `docs/`.
- **Sursa datelor:** setul principal este extras de proiect din rapoartele de meci FBref; istoricul Transfermarkt este o compilatie publica folosita doar ca supliment, iar ablatia arata ca rezultatele nu depind de el.

## Metoda corelatiilor

`extraction/data_scraper.ipynb` foloseste Spearman pentru matricea generala si afiseaza Pearson si Spearman pentru diagrama suturi-suturi pe poarta. `analysis/player_performance_modeling.ipynb` foloseste Pearson in matricea generala deoarece apeleaza `DataFrame.corr()` fara metoda specificata. Corelatiile sunt descriptive si nu implica o relatie cauzala.
