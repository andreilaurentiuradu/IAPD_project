# Documentatie tehnica

Acest document descrie mai detaliat datele, metodologia si rezultatele proiectului. Prezentarea generala si instructiunile de instalare se afla in fisierul README din radacina proiectului.

## Fisierele proiectului

Colectarea datelor se face in `extraction/data_scraper.ipynb`. Notebookul descarca rapoartele de meci FBref si fisierele Transfermarkt si le salveaza in `data/raw/`. El trebuie rulat doar cand datele brute se refac sau se actualizeaza.

Modelarea se afla in `analysis/player_performance_modeling.ipynb`. Notebookul citeste datele brute, construieste caracteristicile, compara modelele, analizeaza erorile, ruleaza ablatia pentru Transfermarkt si scrie rezultatele in `data/processed/`. Scriptul `analysis/run_modeling.py` executa aceleasi celule din terminal, iar `analysis/error_analysis.py` contine analiza erorilor si poate fi rulat si separat.

In `data/processed/` se afla:

* `model_dataset.csv.gz`, setul final de modelare, cu 62.439 de randuri, identificatori, tinta si cele 94 de caracteristici numerice. Cele 326 de coloane one hot pentru competitie, echipa si adversar nu sunt salvate, pentru ca se refac din `league`, `team` si `opponent`.
* `model_comparison.csv`, cu scorurile medii din validare si scorurile de pe test pentru fiecare model.
* `walk_forward_fold_metrics.csv`, cu scorurile fiecarui model pe fiecare fereastra de validare.
* `test_predictions.csv`, cu predictia si probabilitatea fiecarui model pentru fiecare rand din perioada de test.
* `walk_forward_daily_summary.csv`, cu rata observata si probabilitatea medie prezisa pentru fiecare zi de test.
* `competition_metrics.csv`, cu scorurile modelului ales pe fiecare competitie.
* `error_analysis_overall.csv`, `error_analysis_by_competition.csv`, `error_analysis_by_block.csv` si `error_analysis_probability_bins.csv`, cu analiza erorilor la nivel general, pe competitie, pe bloc de test si pe intervale de probabilitate.
* `error_cases.csv`, cu toate randurile clasificate gresit.
* `ablation_transfermarkt.csv`, cu rezultatul modelului ales cu si fara indicatorii Transfermarkt.

Toate aceste fisiere se pot regenera prin rularea notebookului de modelare. Paginile descarcate in `data/cache/` nu sunt necesare pentru antrenare.

## Date

### FBref

Fisierul `data/raw/fbref/fbref_player_match_stats.csv` are 66.731 de randuri si 30 de coloane. Contine 2.163 de meciuri, 4.118 jucatori, 159 de echipe si 8 competitii din sezonul 2023/24, jucate intre 11 august 2023 si 2 iunie 2024: Premier League, La Liga, Ligue 1, Bundesliga, Serie A, Champions League, Europa League si Conference League.

Fiecare rand contine statisticile unui jucator in meciul respectiv: minute, goluri, assisturi, suturi, suturi pe poarta, centrari, cartonase si cateva statistici defensive. Coloana `game_id` identifica meciul, `league` competitia si `team` echipa jucatorului.

### Transfermarkt

Datele despre absente provin din [compilatia publica a utilizatorului salimt](https://github.com/salimt/football-datasets). Folosim trei fisiere: `player_injuries.csv`, cu 143.195 de absente si perioada si motivul fiecareia, `player_profiles.csv`, cu 92.671 de profiluri, nume si aliasuri, si `transfermarkt_player_injury_histories.csv`, care uneste primele doua prin `player_id`.

Jucatorii sunt potriviti cu FBref dupa nume si aliasuri normalizate, iar potrivirile ambigue sunt lasate deoparte. Astfel acoperim 85,5% din randurile FBref. Cand exista un identificator Transfermarkt, il folosim si pentru a separa jucatorii cu acelasi nume. Altfel, cheia jucatorului combina numele, nationalitatea, competitia si echipa. Indicatorii de absenta tin cont doar de evenimentele care au inceput inaintea meciului. Numai 0,36% din randuri au o absenta activa in ziua meciului, iar lipsa unei absente in date nu inseamna neaparat ca jucatorul era apt.

## Tinta

Tinta `high_offensive_performance` este 1 cand jucatorul marcheaza, da un assist sau are cel putin un sut pe poarta in meciul respectiv si 0 in rest. Aproximativ 26,7% din randuri sunt pozitive. Datele contin doar jucatorii care au intrat pe teren, asa ca modelul nu spune cine va fi titular sau daca un jucator va juca.

## Explorarea datelor

Explorarea apare in ambele notebookuri. Notebookul de extragere arata volumul si numarul de goluri si assisturi la 90 de minute pe competitie, relatia dintre suturi si suturi pe poarta si corelatiile Spearman dintre statistici. Notebookul de modelare reia volumele pe competitie, arata distributia contributiilor la gol si o matrice de corelatii Pearson. Cea mai puternica asociere este intre suturi si suturi pe poarta (r = 0,70). Rata de implicare ofensiva variaza intre 24,8% in Serie A si 28,6% in Premier League.

## Caracteristici

Pentru fiecare rand calculam 420 de caracteristici folosind numai meciurile anterioare. Pentru jucator avem medii si sume pe tot istoricul, medii pe ultimele 5, 10 si 20 de aparitii, rate la 90 de minute pentru goluri, assisturi si suturi pe poarta si rata istorica a tintei. Disponibilitatea este descrisa prin media minutelor jucate anterior (`expected_minutes_pre_match`), zilele de la ultima aparitie si varsta. Pentru echipa si adversar calculam media golurilor si a suturilor pe poarta date si primite, pe ultimele 5, 10 si 20 de zile de joc si pe tot istoricul. La acestea se adauga cei 4 indicatori de absenta si variabilele one hot pentru competitie, echipa si adversar.

Ca sa evitam scurgerea de informatie din tinta, istoricul jucatorului este decalat cu un meci (`shift(1)`). Pentru forma echipei, meciurile din aceeasi zi sunt grupate si nu intra in propriile caracteristici.

## Impartirea in timp

Dupa eliminarea randurilor fara minute, a unui rand dublat si a primei aparitii a fiecarui jucator, care nu are istoric, raman 62.439 de randuri din 220 de zile de meci. Primele 176 de zile, de la 18 august 2023 pana la 16 aprilie 2024, formeaza perioada de dezvoltare, cu 52.943 de randuri. Ultimele 44 de zile, de la 17 aprilie pana la 2 iunie 2024, sunt pastrate pentru testul final, cu 9.496 de randuri. Meciurile din aceeasi zi raman mereu in acelasi set.

In dezvoltare folosim patru ferestre de validare, fiecare cu antrenare pe toate zilele anterioare:

* fereastra 1: antrenare intre 18 aug. si 21 oct. 2023, validare intre 22 oct. si 9 dec. 2023
* fereastra 2: antrenare pana la 9 dec. 2023, validare intre 10 dec. 2023 si 20 ian. 2024
* fereastra 3: antrenare pana la 20 ian. 2024, validare intre 21 ian. si 1 mar. 2024
* fereastra 4: antrenare pana la 1 mar. 2024, validare intre 2 mar. si 16 apr. 2024

Testul final este parcurs in cinci blocuri. Inaintea fiecarui bloc, modelele sunt reantrenate pe toate datele de pana in ziua precedenta, asa cum ar fi folosite pe parcursul sezonului:

* blocul 1: 17 pana la 25 apr. 2024, 1.986 de randuri
* blocul 2: 26 apr. pana la 4 mai 2024, 2.466 de randuri
* blocul 3: 5 pana la 13 mai 2024, 2.271 de randuri
* blocul 4: 14 pana la 23 mai 2024, 2.020 de randuri
* blocul 5: 24 mai pana la 2 iun. 2024, 753 de randuri

## Modele

Am comparat cinci modele. Modelul de referinta (`DummyClassifier`) prezice mereu rata pozitiva din antrenare si arata ce scor se obtine fara nicio informatie despre jucator. Regresia logistica este modelul liniar de baza, cu valorile lipsa completate prin mediana si caracteristicile standardizate. Random Forest si Extra Trees sunt ansambluri de arbori care pot surprinde relatii neliniare, iar HistGradientBoosting adauga arbori succesiv, fiecare corectand erorile celor anteriori. Toate modelele antrenate folosesc ponderarea claselor, pentru ca pozitivele sunt in minoritate.

Modelul final este ales dupa average precision medie pe cele patru ferestre de validare. Am preferat AP in locul acuratetii pentru ca, la 27% pozitive, un model care spune mereu 0 are deja acuratete 0,73. Pragul care transforma probabilitatea in decizie 0 sau 1 este ales tot pe datele de dezvoltare, maximizand F1 pe predictiile out of fold. Testul final nu este folosit la nicio alegere.

## Rezultate

Scorurile din `model_comparison.csv`:

* HistGradientBoosting: AP 0,499 in validare, AP 0,534 pe test, prag 0,47, model ales
* Extra Trees: AP 0,497 in validare, AP 0,521 pe test, prag 0,41
* Random Forest: AP 0,495 in validare, AP 0,523 pe test, prag 0,42
* Regresie logistica: AP 0,489 in validare, AP 0,527 pe test, prag 0,48
* Model de referinta: AP 0,267 in validare si pe test, prag 0,50

Pe test, HistGradientBoosting are accuracy 0,665, precision 0,427, recall 0,721, F1 0,537, ROC AUC 0,754 si AP 0,534. Modelul de referinta are o acuratete mai mare, de 0,731, dar nu gaseste niciun caz pozitiv. Diferentele dintre cele patru modele antrenate sunt mici, asa ca alegerea algoritmului conteaza mai putin decat caracteristicile.

## Analiza erorilor

Analiza foloseste predictiile modelului ales pe perioada de test si nu modifica nici modelul, nici pragul. La pragul 0,47 avem 1.842 true positives, 4.474 true negatives, 2.468 false positives si 712 false negatives. Modelul prezice 4.310 cazuri pozitive, desi in realitate sunt 2.554, deci pragul favorizeaza recall. Pe toate cele 10 intervale de probabilitate, rata observata este sub probabilitatea medie prezisa, adica modelul supraestimeaza probabilitatile. Competitiile UEFA au cele mai multe alarme false, dar si cele mai putine randuri de test. Notebookul prezinta aceste rezultate prin matricea de confuzie, graficul de calibrare si graficul erorilor pe competitie.

## Ablatie pentru Transfermarkt

Ca sa verificam cat conteaza sursa auxiliara, am reantrenat HistGradientBoosting cu aceeasi procedura, dar fara cei 4 indicatori de absenta (`injury_history_matched`, `reported_absence_active_pre_match`, `reported_absences_last_365d`, `days_since_last_reported_absence_end`). AP medie in validare scade de la 0,499 la 0,497, AP pe test ramane 0,534, iar ROC AUC pe test creste usor, de la 0,754 la 0,755. Rezultatele nu depind deci de datele Transfermarkt. Identificatorul Transfermarkt ramane folosit doar pentru a deosebi jucatorii cu acelasi nume.

## Limitari

Tinta combina golurile, assisturile si suturile pe poarta si ignora alte forme de contributie, cum ar fi pasele decisive fara assist sau progresia mingii. Adversarul este descris doar prin identitate si prin golurile si suturile pe care le primeste, fara xG sau informatii tactice. Minutele asteptate sunt o medie istorica, iar modelul nu stie cine este titular. Datele Transfermarkt contin absente raportate public, fara data la care raportul a devenit cunoscut.

Am folosit un singur sezon, deci nu am masurat performanta pe alt sezon sau in alte competitii. Probabilitatile nu sunt calibrate, asa ca sunt mai utile pentru ordonarea jucatorilor decat ca procente exacte.

## Rulare

Din radacina proiectului:

```bash
python3 -m pip install -r requirements.txt
python analysis/run_modeling.py
```

A doua comanda reface modelarea, analiza erorilor si ablatia in aproximativ 5 minute, cu rezultate deterministe (`random_state=42`). Daca predictiile exista deja, rapoartele de erori se refac cu `python analysis/error_analysis.py`. Notebookul de modelare poate fi rulat si interactiv, cu kernelul din `.venv`.

Extragerea nu este necesara pentru modelare. Prima rulare completa dureaza cateva ore, deoarece `soccerdata` citeste FBref prin Chrome, cu o pauza de aproximativ 7 secunde intre cereri. Paginile descarcate raman in `data/cache/`, care nu este urcat pe GitHub.
