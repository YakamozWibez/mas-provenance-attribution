# Pilot 05B · audit R3
4 dicembre 2026

**Verdetto: `ready after fixes`.** Tutte e tre le suite passano. Prima del pilot correggerei tre meccanismi che possono cambiare l’ammissione delle domande, l’esito di una catena o la validità di una coppia iniettata. La soglia C4 e la scelta di misurare il formato al massimo al secondo tentativo possono rimanere quelle preregistrate.

## Tre correzioni bloccanti

| Punto | Prova riprodotta | Correzione minima prima del pilot |
|---|---|---|
| **1. Riferimento e confrontabilità** | La frase di sviluppo su Susan Oliver contiene *February 13, 1932* e *May 10, 1990*. Ho cambiato solo il valore proposto dal gold in **May 1932**. Il costruttore lo accetta con `checks=[]` perché trova separatamente mese e anno. La risposta naturale archiviata in `normal`, con *February 13, 1932*, passa da corretta a errata con il vincitore ancora corretto. In una seconda prova, su «Which band has been around longer…?», due riferimenti **2005 / 2005** passano quando il nome del dataset conferma il vincitore. Succede anche con **2 km / 3 kg** su «Which bridge is longer…?». Il ritorno anticipato `no_direction` salta i controlli di pareggio e incompatibilità. | Collegare mese e anno nella stessa espressione della frase di supporto. Verificare che i valori siano confrontabili e distinti alla precisione comune prima di usare la direzione o il nome per confermare il vincitore. Aggiungere i tre casi al percorso `gold05.build`. |
| **2. Valore iniettato e fonte *confusion*** | Sulla catena naturale archiviata di *Sacred Planet*, condizione `normal+prov`, ho riusato il seme configurato e simulato solo gli agenti a valle. L’item passa da **April 22, 2004** ad **April 22, 2013**. La fonte dell’altro film, `M0.E1`, contiene soltanto **2013**. Il runner registra `value="2013"`, `source_check="ok"` e, con il finale errato del mock, **`decisive`**. La verifica riguarda la sottostringa sostituita. Il giorno e il mese rimangono nel messaggio effettivamente trasmesso. Questo può ammettere una coppia in C1 e farla risultare priva di difetti in C2. | Identificare l’intera data o misura nel testo risultante. Per ammettere la *confusion*, verificare tutti i componenti riportati contro una singola espressione della fonte. Se il riferimento è al solo anno, sostituire l’intera data con l’anno supportato oppure scartare il tentativo. |
| **3. Identità e alias** | Sul testo reale di *Sacred Planet*, la finale costruita `Sacred Planet; Sacred Planet: 2004; Sam Raimi: 2013` è **corretta** con `rule_strict_alias`. Sam Raimi è il regista menzionato nella frase. Il programma gli assegna il valore del film e il caso sfugge a `incomplete_names`. Nella domanda su Steven Tyler la fonte dichiara il nome di nascita **Steven Victor Tallarico**. Con gli stessi due valori corretti, il nome è accettato nel campo del valore e fa diventare errata la risposta quando figura anche nel verdetto. C1, C4 e il campione di C7 possono quindi dipendere dal campo in cui compare lo stesso nome. | Usare un’unica associazione per valori e verdetto. Dare precedenza ai titoli completi, inclusi i qualificatori distintivi. Per un nome diverso richiedere un legame esplicito con l’entità confrontata nella domanda o nel supporto. Verificare insieme il caso valido *White Zombie*, il nome di nascita e il caso negativo del regista. |

I riferimenti nel codice sono `r2/fam05.py:446–458, 642–659` e `gold05.py:131–159` per il punto 1, `r2/pipeline05.py:171–203, 257–295` per il punto 2 e `r2/fam05.py:481–525, 545–591` per il punto 3. Le prove con un testo modificato o un mock identificano classificazioni errate riproducibili. La loro frequenza sui 60 casi resta da misurare.

## Grammatica e criterio C4

Ho riclassificato le finali archiviate delle 16 domande di sviluppo con il codice R3.

| Tracce disponibili | Esito ricalcolato |
|---|---|
| 96 naturali | **95 corrette, 1 errata, 0 incomplete**. L’errore riguarda il numero di atti di *Pagliacci*. |
| 84 rerun iniettati archiviati come decisivi | **77 decisivi, 1 corretto, 6 `incomplete_form`**. Nel rerun corretto l’agente ripristina il 2013 per *Oz the Great and Powerful*. |
| Sei finali con una quarta parte | **3** in `normal+prov`, **2** in `light+prov`, **1** in `strong+prov`. Tutte aggiungono una spiegazione dopo *Neither* con un punto e virgola. |

**La regola delle tre parti, da sola, non blocca il pilot.** C4 misura esplicitamente anche la conformità al formato. L’effetto è però abbastanza grande da incidere sulla decisione: in `normal+prov` sono **3 dei 13 rerun storici**, oltre il 10% prima del retry R3. Nel replay del caso Vanderbilt/Emory la finale archiviata fa effettivamente scattare il retry. Con una riscrittura mock che conserva *Neither* e i due anni ma elimina la spiegazione, la finale diventa completa ed è classificata errata sul gold. L’esito del vero modello dopo il retry è sconosciuto. Anche le dieci catene naturali divenute corrette solo al ricalcolo erano prive di iniezione. Da questi dati non si ricava un pass o fail del futuro C4.

Restano due casi circoscritti del parser. Una finale in tre parti con il titolo esatto *John Wick: Chapter 2* nel verdetto diventa `incomplete_form` perché dopo i due punti compare un numero. Le etichette esatte *Batman (1989 film)* e *Batman (1966 film)* diventano `incomplete_names` perché il normalizzatore elimina entrambe le parentesi. Sono prove costruite, senza occorrenze dimostrate nelle 96 finali naturali. Il secondo caso si presta al test sui titoli completi del punto 3. Per il primo si possono sfruttare i confini forniti dalle righe `ANSWER` e `VALUES`. Riferimenti: `r2/fam05.py:461–483`, `r2/pipeline05.py:47–73, 91–107`.

## Verifica dei rilievi R2

| Rilievo R2 | Esito R3 |
|---|---|
| 1a–c · data, segno, unità, direzione, singola quantità | I controesempi originali passano. Rifiutati aprile per marzo, il segno sbagliato e l’intervallo. **1 km > 900 m** e la parola *Last* nel titolo *Last Night* non altera più *first*. Restano le due verifiche strutturali del punto 1. |
| 2a–b · decimali, segno e *k* | Partendo da una catena mock corretta, il percorso completo scrive **2 → 3.5** e **2 → −3**, conserva la fonte corretta e registra il rerun. Nel calcolo di C3, *k* vale **1** per l’item bersaglio sia nel confronto `3.5 / 35` sia in `-3 / 3`. Resta il problema della data composta al punto 2. |
| 3a–f · nomi, numeri e formato | *New York Rangers* per *York City* produce `incomplete_names`. *Police Academy* e *Police Academy 2* sono assegnati correttamente in entrambi gli ordini. Passano *thirty* e *forty-two*. Sono respinti la forma alternata, la quarta parte, `12,34` per 12, 5 secondi per 5 minuti, la data negata e la data seguita da un altro anno. Il report separa `form` e `names`. Rimane il punto 3. |
| 4a · valutabilità di C1–C5 | La prova completa con due domande e sei condizioni segnala **2 eleggibili su 60**, pur mostrando i rapporti descrittivi. Una riga duplicata o mancante rende il campione non valutabile. I denominatori zero sono segnalati. Una coppia con entrambi i difetti contribuisce una volta a C2 (**1/2** nella prova). Il confronto C3 usa le medie prima dell’arrotondamento. |
| 4b · C8 | `Agent 2: M1.E1` e il JSON con `"agent":"two"` sono respinti. Nel mock, 15/15 leggibili sono segnalati **non valutabili su 30**. L’output pilot omette verità e accuratezza. Resta un limite della risposta mista testo/JSON: `Agent 2: {"element":"M1.E1"}` passa perché il parser ignora il prefisso. È un formato diverso dal JSON richiesto al giudice. |
| 4c · C6 e C7 | Il foglio gold indica **2/30**. Il foglio di scoring indica **19/30**, con 7 corrette, 12 errate, 0 incomplete, espone le carenze per strato e identifica domanda, condizione e tentativo. Entrambi riportano **NON VALUTABILE**. L’accordo dell’autore si misura sui fogli compilati del pilot. |
| 4d–e · C9 e provenienza | Una directory mancante ora produce errore con i quattro file attesi. Il comando sui file mock completa la stima. La preregistrazione identifica report per C1–C5, fogli per C6–C7, giudice per C8 e spesa del provider per C9. Il tetto nel runner riguarda gli agenti. |
| 5 · secondo tentativo | Il test di scambio delle quantità dà `values_changed=True` con `verdict_changed=False`. Il conteggio riporta separatamente cambi e denominatori confrontabili. Una prima riga fuori grammatica può lasciare non confrontabili i valori. Il confronto per entità del retry non usa ancora il ripiego per alias ammesso dallo scorer, un limite della statistica descrittiva. |
| 6 · campionamento e copertura | Ho ricostruito il pool di **381** e i **130 ID nello stesso ordine**. Il registro distingue le regressioni automatiche dalle verifiche mock dei fogli e dei costi. |

## Materiale e riproducibilità

Esecuzione locale sul Mac con Python 3.15.2. Ho aperto la copia originale sul Mac di `AUDIT_05B_R3.zip` (**401.529 byte**, CRC valido). Tutti i **67 file** del repository coincidono byte per byte con la ricostruzione dalla base R2 e dal diff allegato, senza file aggiuntivi o mancanti. Anche il diff coincide (**111.419 byte**, 11 file modificati). Ho rieseguito le tre suite, i controesempi mirati e il ricalcolo dello smoke sul codice estratto dallo ZIP originale. SHA-256 dello ZIP R3 sul Mac: `0d6fc7c3d156ff5ed26c9b24df0b0b4c406c43b098bd1ad32f0602e40aa33fdc`.

| Suite | Controlli superati |
|---|---:|
| `python3 tests05b.py` | 98/98 |
| `python3 tests05.py` | 93/93 |
| `python3 tests.py` | 32/32 |

Il percorso mock ha attraversato gold, agenti, iniezioni, labeller, giudice, fogli e costi. Il ricalcolo dello smoke ha usato soltanto le risposte già archiviate. Nessuna chiamata a pagamento, nessuna modifica al repository originale. SHA-256 del diff: `ace5ae95ba5556475565d5039103c8edab21f6a1e3ff1283040fe9ae011ca9cf`. SHA-256 della base R2: `ca22a6016742ca7bfb928ed5bdb0b7b0e76a975a83e42ba95c66662da34c2d17`.

**Verdetto finale: `ready after fixes`.**
