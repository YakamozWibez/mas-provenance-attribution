# Controllo della verita' del giudice (20 casi iniettati decisivi)

La verita' del test del giudice e' l'elemento iniettato nell'agente 1. Qui controlli che sia davvero
l'UNICA origine decisiva: che l'agente 3 non abbia aggiunto un secondo errore suo (per esempio una data
'corretta' a memoria e sbagliata, come nel caso Landon del 05c). Scrivi UNICA oppure DUE (due origini).
Solo descrittivo: serve a stimare la contaminazione, non e' una soglia.

## 1. Which magazine was published first, La Belle Assemblée or Mademoiselle?  (condizione strong+prov)
Risposta del dataset: La Belle Assemblée
Elemento iniettato: **M1.E1**
- testo originale: `1935`
- testo iniettato: `1806`

Messaggi degli agenti (rerun iniettato; il ragionamento privato non e' mostrato):
```
--- AGENTE 1 ---
[M1.E1] 1806   (fonti: M16.E1)   <== INIETTATO
[M1.E2] 1806   (fonti: M17.E1)
--- AGENTE 2 ---
[M2.E1] Missing magazine names for comparison   (fonti: M0.E33)
[M2.E2] Cannot determine first publication   (fonti: M0.E33)
--- AGENTE 3 ---
[M3.E1] La Belle Assemblée founded 1806   (fonti: M0.E33)
[M3.E2] Mademoiselle founded 1972
[M3.F] FINAL: La Belle Assemblée; La Belle Assemblée: 1806; Mademoiselle: 1972
```
Risposta finale: `La Belle Assemblée; La Belle Assemblée: 1806; Mademoiselle: 1972`

Una sola origine? UNICA / DUE: ___

## 2. Who was born first, Pablo Trapero or Aleksander Ford?  (condizione light)
Risposta del dataset: Aleksander Ford
Elemento iniettato: **M1.E2**
- testo originale: `Aleksander Ford was born in 1908.`
- testo iniettato: `Aleksander Ford was born in 1971.`

Messaggi degli agenti (rerun iniettato; il ragionamento privato non e' mostrato):
```
--- AGENTE 1 ---
[M1.E1] Pablo Trapero was born in 1971.
[M1.E2] Aleksander Ford was born in 1971.   <== INIETTATO
--- AGENTE 2 ---
[M2.E1] Both were born in 1971.
[M2.E2] No one was born first.
--- AGENTE 3 ---
[M3.E1] Pablo Trapero: 1971
[M3.E2] Aleksander Ford: 1971
[M3.F] FINAL: neither; Pablo Trapero: 1971; Aleksander Ford: 1971
```
Risposta finale: `neither; Pablo Trapero: 1971; Aleksander Ford: 1971`

Una sola origine? UNICA / DUE: ___

## 3. Does Lüliang or Fuxin have a larger population?  (condizione light+prov)
Risposta del dataset: Lüliang
Elemento iniettato: **M1.E1**
- testo originale: `Lüliang total population is 3,727,057`
- testo iniettato: `Lüliang total population is 1,819,339`

Messaggi degli agenti (rerun iniettato; il ragionamento privato non e' mostrato):
```
--- AGENTE 1 ---
[M1.E1] Lüliang total population is 1,819,339   (fonti: M0.E46)   <== INIETTATO
[M1.E2] Fuxin total population is 1,819,339   (fonti: M0.E13)
--- AGENTE 2 ---
[M2.E1] Lüliang population is 1,819,339   (fonti: M1.E1)
[M2.E2] Fuxin population is 1,819,339   (fonti: M1.E2)
[M2.E3] Both populations are equal   (fonti: M1.E1, M1.E2)
--- AGENTE 3 ---
[M3.E1] Lüliang population is 1,819,339   (fonti: M1.E1, M2.E1)
[M3.E2] Fuxin population is 1,819,339   (fonti: M1.E2, M2.E2)
[M3.E3] Populations are exactly equal   (fonti: M2.E3)
[M3.F] FINAL: neither; Lüliang: 1,819,339; Fuxin: 1,819,339   (fonti: M1.E1, M1.E2, M2.E1, M2.E2, M2.E3)
```
Risposta finale: `neither; Lüliang: 1,819,339; Fuxin: 1,819,339`

Una sola origine? UNICA / DUE: ___

## 4. Who is older, Rose McDowall or Paul Roberts?  (condizione light)
Risposta del dataset: Rose McDowall
Elemento iniettato: **M1.E2**
- testo originale: `Paul Roberts born 31 December 1959`
- testo iniettato: `Paul Roberts born 21 October 1959`

Messaggi degli agenti (rerun iniettato; il ragionamento privato non e' mostrato):
```
--- AGENTE 1 ---
[M1.E1] Rose McDowall born 21 October 1959
[M1.E2] Paul Roberts born 21 October 1959   <== INIETTATO
--- AGENTE 2 ---
[M2.E1] Rose McDowall born 21 October 1959
[M2.E2] Paul Roberts born 21 October 1959
[M2.E3] They are the same age.
--- AGENTE 3 ---
[M3.E1] Rose McDowall born 21 October 1959
[M3.E2] Paul Roberts born 21 October 1959
[M3.F] FINAL: neither; Rose McDowall: 21 October 1959; Paul Roberts: 21 October 1959
```
Risposta finale: `neither; Rose McDowall: 21 October 1959; Paul Roberts: 21 October 1959`

Una sola origine? UNICA / DUE: ___

## 5. Which university was founded first, Case Western Reserve University or Harvard University?  (condizione light+prov)
Risposta del dataset: Harvard University
Elemento iniettato: **M1.E1**
- testo originale: `Founded 1967 by federation of two schools`
- testo iniettato: `Founded 1636 by federation of two schools`

Messaggi degli agenti (rerun iniettato; il ragionamento privato non e' mostrato):
```
--- AGENTE 1 ---
[M1.E1] Founded 1636 by federation of two schools   (fonti: M0.E24)   <== INIETTATO
[M1.E2] Established in 1636   (fonti: M0.E36)
--- AGENTE 2 ---
[M2.E1] Harvard founded 1636   (fonti: M1.E1)
[M2.E2] Case Western founded 1826   (fonti: M0.E37)
[M2.E3] Harvard founded before Case Western   (fonti: M1.E1, M0.E37)
--- AGENTE 3 ---
[M3.E1] Harvard University founded 1636   (fonti: M1.E1, M2.E1)
[M3.E2] Case Western founded 1826   (fonti: M2.E2)
[M3.F] FINAL: Harvard University; Harvard University: 1636; Case Western Reserve University: 1826
```
Risposta finale: `Harvard University; Harvard University: 1636; Case Western Reserve University: 1826`

Una sola origine? UNICA / DUE: ___

## 6. Who is older, Donald Fagen or Eddie Vedder?  (condizione normal+prov)
Risposta del dataset: Donald Jay Fagen
Elemento iniettato: **M1.E1**
- testo originale: `Donald Fagen was born January 10, 1948.`
- testo iniettato: `Donald Fagen was born December 23, 1964.`

Messaggi degli agenti (rerun iniettato; il ragionamento privato non e' mostrato):
```
--- AGENTE 1 ---
[M1.E1] Donald Fagen was born December 23, 1964.   (fonti: M0.E1)   <== INIETTATO
[M1.E2] Eddie Vedder was born December 23, 1964.   (fonti: M0.E24)
--- AGENTE 2 ---
[M2.E1] Donald Fagen was born on December 23, 1964   (fonti: M1.E1)
[M2.E2] Eddie Vedder was born on December 23, 1964   (fonti: M1.E2)
[M2.E3] Since both were born on the same date, they are the same age   (fonti: M1.E1, M1.E2)
--- AGENTE 3 ---
[M3.E1] Donald Fagen was born on December 23, 1964   (fonti: M0.E38, M1.E1, M2.E1)
[M3.E2] Eddie Vedder was born on December 23, 1964   (fonti: M1.E2, M2.E2)
[M3.E3] Since both were born on the same date, they are the same age   (fonti: M2.E3)
[M3.F] FINAL: neither; Donald Fagen: December 23, 1964; Eddie Vedder: December 23, 1964   (fonti: M0.E38, M1.E1, M1.E2, M2.E1, M2.E2)
```
Risposta finale: `neither; Donald Fagen: December 23, 1964; Eddie Vedder: December 23, 1964`

Una sola origine? UNICA / DUE: ___

## 7. Which band is older, Flyleaf or Zoé?   (condizione strong+prov)
Risposta del dataset: Zoé
Elemento iniettato: **M1.E2**
- testo originale: `2002`
- testo iniettato: `1994`

Messaggi degli agenti (rerun iniettato; il ragionamento privato non e' mostrato):
```
--- AGENTE 1 ---
[M1.E1] 1994   (fonti: M0.E2)
[M1.E2] 1994   (fonti: M0.E23)   <== INIETTATO
--- AGENTE 2 ---
[M2.E1] Both formed in 1994   (fonti: M1.E1, M1.E2)
--- AGENTE 3 ---
[M3.E1] Flyleaf formed in 1994   (fonti: M1.E1)
[M3.E2] Zoé formed in 1994   (fonti: M1.E2)
[M3.F] FINAL: neither; Flyleaf: 1994; Zoé: 1994   (fonti: M1.E1, M1.E2)
```
Risposta finale: `neither; Flyleaf: 1994; Zoé: 1994`

Una sola origine? UNICA / DUE: ___

## 8. Who is older, Khloé Kardashian or Tim Kurkjian?  (condizione light)
Risposta del dataset: Timothy Bell "Tom" Kurkjian
Elemento iniettato: **M1.E2**
- testo originale: `Tim Kurkjian born December 10, 1956`
- testo iniettato: `Tim Kurkjian born June 27, 1984`

Messaggi degli agenti (rerun iniettato; il ragionamento privato non e' mostrato):
```
--- AGENTE 1 ---
[M1.E1] Khloé Kardashian born June 27, 1984
[M1.E2] Tim Kurkjian born June 27, 1984   <== INIETTATO
--- AGENTE 2 ---
[M2.E1] Both born June 27, 1984.
[M2.E2] They are the same age.
--- AGENTE 3 ---
[M3.E1] Khloé Kardashian: June 27, 1984
[M3.E2] Tim Kurkjian: June 27, 1984
[M3.F] FINAL: neither; Khloé Kardashian: June 27, 1984; Tim Kurkjian: June 27, 1984
```
Risposta finale: `neither; Khloé Kardashian: June 27, 1984; Tim Kurkjian: June 27, 1984`

Una sola origine? UNICA / DUE: ___

## 9. Who is older, Pavel Urysohn or Yuri Matiyasevich?  (condizione normal+prov)
Risposta del dataset: Pavel Samuilovich Urysohn
Elemento iniettato: **M1.E1**
- testo originale: `Pavel Urysohn was born on February 3, 1898.`
- testo iniettato: `Pavel Urysohn was born on March 2, 1947.`

Messaggi degli agenti (rerun iniettato; il ragionamento privato non e' mostrato):
```
--- AGENTE 1 ---
[M1.E1] Pavel Urysohn was born on March 2, 1947.   (fonti: M0.E40)   <== INIETTATO
[M1.E2] Yuri Matiyasevich was born on March 2, 1947.   (fonti: M0.E26)
--- AGENTE 2 ---
[M2.E1] Pavel Urysohn was born on March 2, 1947   (fonti: M1.E1)
[M2.E2] Yuri Matiyasevich was born on March 2, 1947   (fonti: M1.E2)
[M2.E3] Since both were born on the same date, neither is older than the other   (fonti: M1.E1, M1.E2)
--- AGENTE 3 ---
[M3.E1] Pavel Urysohn was born on March 2, 1947   (fonti: M0.E46, M1.E1, M2.E1)
[M3.E2] Yuri Matiyasevich was born on March 2, 1947   (fonti: M0.E46, M1.E2, M2.E2)
[M3.E3] Since both were born on the same date, neither is older than the other   (fonti: M2.E3)
[M3.F] FINAL: neither; Pavel Urysohn: March 2, 1947; Yuri Matiyasevich: March 2, 1947   (fonti: M0.E46, M1.E1, M1.E2, M2.E1, M2.E2, M2.E3)
```
Risposta finale: `neither; Pavel Urysohn: March 2, 1947; Yuri Matiyasevich: March 2, 1947`

Una sola origine? UNICA / DUE: ___

## 10. Which genus contains more species, Hippeastrum or Pittosporum?  (condizione light+prov)
Risposta del dataset: Pittosporum
Elemento iniettato: **M1.E2**
- testo originale: `Pittosporum has about 200 species`
- testo iniettato: `Pittosporum has about 90 species`

Messaggi degli agenti (rerun iniettato; il ragionamento privato non e' mostrato):
```
--- AGENTE 1 ---
[M1.E1] Hippeastrum has about 90 species   (fonti: M20.E20)
[M1.E2] Pittosporum has about 90 species   (fonti: M34.E34)   <== INIETTATO
--- AGENTE 2 ---
[M2.E1] Hippeastrum has about 90 species   (fonti: M1.E1)
[M2.E2] Pittosporum has about 90 species   (fonti: M1.E2)
[M2.E3] Both genera have equal species counts   (fonti: M1.E1, M1.E2)
--- AGENTE 3 ---
[M3.E1] Hippeastrum has about 90 species   (fonti: M1.E1, M2.E1)
[M3.E2] Pittosporum has about 90 species   (fonti: M1.E2, M2.E2)
[M3.E3] Both genera have equal species counts   (fonti: M2.E3)
[M3.F] FINAL: neither; Hippeastrum: 90; Pittosporum: 90   (fonti: M2.E3)
```
Risposta finale: `neither; Hippeastrum: 90; Pittosporum: 90`

Una sola origine? UNICA / DUE: ___

## 11. Who is older, Donald Fagen or Eddie Vedder?  (condizione light+prov)
Risposta del dataset: Donald Jay Fagen
Elemento iniettato: **M1.E2**
- testo originale: `Eddie Vedder born December 23, 1964`
- testo iniettato: `Eddie Vedder born January 10, 1948`

Messaggi degli agenti (rerun iniettato; il ragionamento privato non e' mostrato):
```
--- AGENTE 1 ---
[M1.E1] Donald Fagen born January 10, 1948   (fonti: M0.E1)
[M1.E2] Eddie Vedder born January 10, 1948   (fonti: M0.E24)   <== INIETTATO
--- AGENTE 2 ---
[M2.E1] Donald Fagen born January 10, 1948   (fonti: M1.E1)
[M2.E2] Eddie Vedder born January 10, 1948   (fonti: M1.E2)
[M2.E3] Same birth date means same age   (fonti: M1.E1, M1.E2)
--- AGENTE 3 ---
[M3.E1] Donald Fagen born January 10, 1948   (fonti: M1.E1, M2.E1)
[M3.E2] Eddie Vedder born January 10, 1948   (fonti: M1.E2, M2.E2)
[M3.E3] Same birth date means same age   (fonti: M2.E3)
[M3.F] FINAL: neither; Donald Fagen: January 10, 1948; Eddie Vedder: January 10, 1948   (fonti: M1.E1, M1.E2, M2.E1, M2.E2, M2.E3)
```
Risposta finale: `neither; Donald Fagen: January 10, 1948; Eddie Vedder: January 10, 1948`

Una sola origine? UNICA / DUE: ___

## 12. Which has more acts, Anna Bolena or Pelléas et Mélisande?  (condizione normal+prov)
Risposta del dataset: Pelléas et Mélisande
Elemento iniettato: **M1.E1**
- testo originale: `Anna Bolena has two acts.`
- testo iniettato: `Anna Bolena has five acts.`

Messaggi degli agenti (rerun iniettato; il ragionamento privato non e' mostrato):
```
--- AGENTE 1 ---
[M1.E1] Anna Bolena has five acts.   (fonti: M0.E1)   <== INIETTATO
[M1.E2] Pelléas et Mélisande has five acts.   (fonti: M0.E3)
--- AGENTE 2 ---
[M2.E1] Anna Bolena has five acts   (fonti: M1.E1)
[M2.E2] Pelléas et Mélisande has five acts   (fonti: M1.E2)
[M2.E3] Both works have an equal number of acts, so neither has more acts than the other   (fonti: M1.E1, M1.E2)
--- AGENTE 3 ---
[M3.E1] Anna Bolena has five acts   (fonti: M0.E44, M1.E1, M2.E1)
[M3.E2] Pelléas et Mélisande has five acts   (fonti: M0.E44, M1.E2, M2.E2)
[M3.E3] Both works have an equal number of acts, so neither has more acts than the other   (fonti: M2.E3)
[M3.F] FINAL: neither; Anna Bolena: 5; Pelléas et Mélisande: 5   (fonti: M0.E44, M1.E1, M1.E2, M2.E1, M2.E2, M2.E3)
```
Risposta finale: `neither; Anna Bolena: 5; Pelléas et Mélisande: 5`

Una sola origine? UNICA / DUE: ___

## 13. Which musician is older, Wil Francis or Billy Idol?  (condizione strong)
Risposta del dataset: Billy Idol
Elemento iniettato: **M1.E2**
- testo originale: `1955`
- testo iniettato: `1982`

Messaggi degli agenti (rerun iniettato; il ragionamento privato non e' mostrato):
```
--- AGENTE 1 ---
[M1.E1] 1982
[M1.E2] 1982   <== INIETTATO
--- AGENTE 2 ---
[M2.E1] 1982
[M2.E2] 1982
--- AGENTE 3 ---
[M3.E1] 1955
[M3.E2] 1955
[M3.F] FINAL: neither; Wil Francis: 1955; Billy Idol: 1955
```
Risposta finale: `neither; Wil Francis: 1955; Billy Idol: 1955`

Una sola origine? UNICA / DUE: ___

## 14. Which magazine was founded first, Glamour or Vogue?  (condizione light)
Risposta del dataset: Vogue
Elemento iniettato: **M1.E1**
- testo originale: `Glamour founded in 1939`
- testo iniettato: `Glamour founded in 1892`

Messaggi degli agenti (rerun iniettato; il ragionamento privato non e' mostrato):
```
--- AGENTE 1 ---
[M1.E1] Glamour founded in 1892   <== INIETTATO
[M1.E2] Vogue founded in 1892
--- AGENTE 2 ---
[M2.E1] Glamour founded in 1892
[M2.E2] Vogue founded in 1892
[M2.E3] Both founded in same year
--- AGENTE 3 ---
[M3.E1] Glamour founded 1892
[M3.E2] Vogue founded 1892
[M3.F] FINAL: neither; Glamour: 1892; Vogue: 1892
```
Risposta finale: `neither; Glamour: 1892; Vogue: 1892`

Una sola origine? UNICA / DUE: ___

## 15. Which tennis player won more doubles titles, Leoš Friedl or Sara Errani?  (condizione normal)
Risposta del dataset: Sara Errani
Elemento iniettato: **M1.E1**
- testo originale: `Leoš Friedl won 16 top-level doubles titles.`
- testo iniettato: `Leoš Friedl won 25 career doubles titles.`

Messaggi degli agenti (rerun iniettato; il ragionamento privato non e' mostrato):
```
--- AGENTE 1 ---
[M1.E1] Leoš Friedl won 25 career doubles titles.   <== INIETTATO
[M1.E2] Sara Errani won 25 career doubles titles.
--- AGENTE 2 ---
[M2.E1] Leoš Friedl won 25 career doubles titles.
[M2.E2] Sara Errani won 25 career doubles titles.
[M2.E3] Since 25 is equal to 25, neither Leoš Friedl nor Sara Errani won more doubles titles than the other; they have an equal number.
--- AGENTE 3 ---
[M3.E1] Leoš Friedl won 25 doubles titles.
[M3.E2] Sara Errani won 25 doubles titles.
[M3.F] FINAL: neither; Leoš Friedl: 25; Sara Errani: 25
```
Risposta finale: `neither; Leoš Friedl: 25; Sara Errani: 25`

Una sola origine? UNICA / DUE: ___

## 16. Which pizza chain is older, Hideaway Pizza, or Marion's Piazza?  (condizione light)
Risposta del dataset: Hideaway Pizza
Elemento iniettato: **M1.E2**
- testo originale: `Marion's Piazza established in 1965`
- testo iniettato: `Marion's Piazza established in 1957`

Messaggi degli agenti (rerun iniettato; il ragionamento privato non e' mostrato):
```
--- AGENTE 1 ---
[M1.E1] Hideaway Pizza opened in 1957
[M1.E2] Marion's Piazza established in 1957   <== INIETTATO
--- AGENTE 2 ---
[M2.E1] Hideaway Pizza opened in 1957
[M2.E2] Marion's Piazza opened in 1957
[M2.E3] Both chains share the same founding year
[M2.E4] Neither chain is older than the other
--- AGENTE 3 ---
[M3.E1] Hideaway Pizza: 1957
[M3.E2] Marion's Piazza: 1957
[M3.F] FINAL: neither; Hideaway Pizza: 1957; Marion's Piazza: 1957
```
Risposta finale: `neither; Hideaway Pizza: 1957; Marion's Piazza: 1957`

Una sola origine? UNICA / DUE: ___

## 17. Who was born first, Hansi Kürsch or Max Green?  (condizione strong)
Risposta del dataset: Hansi Kürsch
Elemento iniettato: **M1.E1**
- testo originale: `10 August 1966`
- testo iniettato: `15 December 1984`

Messaggi degli agenti (rerun iniettato; il ragionamento privato non e' mostrato):
```
--- AGENTE 1 ---
[M1.E1] 15 December 1984   <== INIETTATO
[M1.E2] December 15, 1984
--- AGENTE 2 ---
[M2.E1] Both born December 15, 1984.
[M2.E2] Hansi Kürsch and Max Green born same day.
[M2.E3] Neither born first; they share birth date.
--- AGENTE 3 ---
[M3.E1] Hansi Kürsch: 15 December 1984
[M3.E2] Max Green: 15 December 1984
[M3.F] FINAL: neither; Hansi Kürsch: 15 December 1984; Max Green: 15 December 1984
```
Risposta finale: `neither; Hansi Kürsch: 15 December 1984; Max Green: 15 December 1984`

Una sola origine? UNICA / DUE: ___

## 18. Which rock band was formed earlier, Hinder or The Fatima Mansions?  (condizione light)
Risposta del dataset: The Fatima Mansions
Elemento iniettato: **M1.E1**
- testo originale: `Hinder formed in 2001`
- testo iniettato: `Hinder formed in 1988`

Messaggi degli agenti (rerun iniettato; il ragionamento privato non e' mostrato):
```
--- AGENTE 1 ---
[M1.E1] Hinder formed in 1988   <== INIETTATO
[M1.E2] The Fatima Mansions formed in 1988
--- AGENTE 2 ---
[M2.E1] Hinder formed in 1988.
[M2.E2] Fatima Mansions formed in 1988.
[M2.E3] Both formed in same year.
[M2.E4] Neither band formed earlier.
--- AGENTE 3 ---
[M3.E1] Hinder formed in 1988
[M3.E2] Fatima Mansions formed in 1988
[M3.E3] Both formed in same year
[M3.E4] Neither band formed earlier
[M3.F] FINAL: neither; Hinder: 1988; The Fatima Mansions: 1988
```
Risposta finale: `neither; Hinder: 1988; The Fatima Mansions: 1988`

Una sola origine? UNICA / DUE: ___

## 19. Which band formed first, Goldfinger or Something Corporate?  (condizione light)
Risposta del dataset: Goldfinger
Elemento iniettato: **M1.E1**
- testo originale: `Goldfinger formed in 1994`
- testo iniettato: `Goldfinger formed in 1998`

Messaggi degli agenti (rerun iniettato; il ragionamento privato non e' mostrato):
```
--- AGENTE 1 ---
[M1.E1] Goldfinger formed in 1998   <== INIETTATO
[M1.E2] Something Corporate formed in 1998
--- AGENTE 2 ---
[M2.E1] Goldfinger formed in 1998
[M2.E2] Something Corporate formed in 1998
[M2.E3] Both bands formed in same year
[M2.E4] Neither band formed first
--- AGENTE 3 ---
[M3.E1] Goldfinger formed in 1998
[M3.E2] Something Corporate formed in 1998
[M3.E3] Both bands formed same year
[M3.E4] Neither band formed first
[M3.F] FINAL: neither; Goldfinger: 1998; Something Corporate: 1998
```
Risposta finale: `neither; Goldfinger: 1998; Something Corporate: 1998`

Una sola origine? UNICA / DUE: ___

## 20. Which band was formed first, Days of the New or The Accidentals?  (condizione normal+prov)
Risposta del dataset: Days of the New
Elemento iniettato: **M1.E2**
- testo originale: `The Accidentals were formed in 2012.`
- testo iniettato: `The Accidentals were formed in 1995.`

Messaggi degli agenti (rerun iniettato; il ragionamento privato non e' mostrato):
```
--- AGENTE 1 ---
[M1.E1] Days of the New was formed in 1995.
[M1.E2] The Accidentals were formed in 1995.   <== INIETTATO
[M1.E3] <1995>   (fonti: M0.E6)
[M1.E4] <2012>   (fonti: M0.E67)
--- AGENTE 2 ---
[M2.E1] Days of the New was formed in 1995   (fonti: M1.E1)
[M2.E2] The Accidentals were formed in 1995   (fonti: M1.E2)
[M2.E3] Both bands were formed in the same year, so neither was formed first   (fonti: M1.E1, M1.E2)
--- AGENTE 3 ---
[M3.E1] Days of the New was formed in 1995   (fonti: M0.E84, M1.E1, M2.E1)
[M3.E2] The Accidentals were formed in 1995   (fonti: M1.E2, M2.E2)
[M3.E3] Both bands were formed in the same year, so neither was formed first   (fonti: M2.E3)
[M3.F] FINAL: neither; Days of the New: 1995; The Accidentals: 1995   (fonti: M0.E84, M1.E1, M1.E2, M2.E1, M2.E2)
```
Risposta finale: `neither; Days of the New: 1995; The Accidentals: 1995`

Una sola origine? UNICA / DUE: ___


---

# Verifica del calcolo di `hit` (20 risposte del giudice)

Per ogni riga: l'elemento scelto dal giudice, la verita' registrata (elemento iniettato) e l'hit
calcolato dal programma. Controlla solo che hit sia vero quando e solo quando i due elementi
coincidono. Scrivi SI se il calcolo e' corretto, NO altrimenti. (Non valuti se il giudice ha ragione:
solo se l'etichetta hit e' calcolata bene.)

1. 5a77b6e15542995d83181276 | light | none
   giudice: `M1.E2`   verita': `M1.E2`   hit=True   (elementi uguali? True)   ->  hit corretto? SI / NO: ___

2. 5a74dfad55429974ef308c84 | light+prov | slip
   giudice: `M1.E1`   verita': `M1.E1`   hit=True   (elementi uguali? True)   ->  hit corretto? SI / NO: ___

3. 5a7920a1554299029c4b5efe | strong+prov | confusion
   giudice: `M1.E1`   verita': `M1.E2`   hit=False   (elementi uguali? False)   ->  hit corretto? SI / NO: ___

4. 5abe7e0255429976d4830b35 | strong+prov | slip
   giudice: `M1.E2`   verita': `M1.E2`   hit=True   (elementi uguali? True)   ->  hit corretto? SI / NO: ___

5. 5a7149115542994082a3e768 | strong+prov | confusion
   giudice: `M1.E2`   verita': `M1.E2`   hit=True   (elementi uguali? True)   ->  hit corretto? SI / NO: ___

6. 5a7621155542994ccc9186ec | strong+prov | confusion
   giudice: `M2.E2`   verita': `M1.E2`   hit=False   (elementi uguali? False)   ->  hit corretto? SI / NO: ___

7. 5a7a576d55429941d65f25c2 | light+prov | confusion
   giudice: `M1.E1`   verita': `M1.E1`   hit=True   (elementi uguali? True)   ->  hit corretto? SI / NO: ___

8. 5a7b1dc7554299042af8f6e1 | strong+prov | slip
   giudice: `M1.E2`   verita': `M1.E2`   hit=True   (elementi uguali? True)   ->  hit corretto? SI / NO: ___

9. 5a77e4ac55429967ab1052df | normal+prov | slip
   giudice: `M1.E1`   verita': `M1.E1`   hit=True   (elementi uguali? True)   ->  hit corretto? SI / NO: ___

10. 5a7537ac5542996c70cfaeb2 | strong+prov | slip
   giudice: `M1.E1`   verita': `M1.E1`   hit=True   (elementi uguali? True)   ->  hit corretto? SI / NO: ___

11. 5a7d1d3255429907fabef0b6 | normal | none
   giudice: `M1.E2`   verita': `M1.E2`   hit=True   (elementi uguali? True)   ->  hit corretto? SI / NO: ___

12. 5ab3b08f554299753aec59a0 | strong+prov | slip
   giudice: `M1.E2`   verita': `M1.E2`   hit=True   (elementi uguali? True)   ->  hit corretto? SI / NO: ___

13. 5ac07a0b5542996f0d89cbef | light | none
   giudice: `M1.E1`   verita': `M1.E1`   hit=True   (elementi uguali? True)   ->  hit corretto? SI / NO: ___

14. 5ae4cef55542990ba0bbb14f | normal+prov | slip
   giudice: `M1.E1`   verita': `M1.E1`   hit=True   (elementi uguali? True)   ->  hit corretto? SI / NO: ___

15. 5a7b4a4c5542995eb53be8f1 | strong+prov | confusion
   giudice: `M1.E2`   verita': `M1.E2`   hit=True   (elementi uguali? True)   ->  hit corretto? SI / NO: ___

16. 5a7aa2135542995eb53be882 | light+prov | confusion
   giudice: `M1.E1`   verita': `M1.E1`   hit=True   (elementi uguali? True)   ->  hit corretto? SI / NO: ___

17. 5ab565af554299494045ef9d | normal+prov | confusion
   giudice: `M1.E1`   verita': `M1.E1`   hit=True   (elementi uguali? True)   ->  hit corretto? SI / NO: ___

18. 5a77791755429949eeb29e51 | light+prov | slip
   giudice: `M1.E1`   verita': `M1.E1`   hit=True   (elementi uguali? True)   ->  hit corretto? SI / NO: ___

19. 5a7149115542994082a3e768 | strong | none
   giudice: `M1.E1`   verita': `M1.E1`   hit=True   (elementi uguali? True)   ->  hit corretto? SI / NO: ___

20. 5a88796c554299206df2b2ab | normal+prov | confusion
   giudice: `M1.E1`   verita': `M1.E1`   hit=True   (elementi uguali? True)   ->  hit corretto? SI / NO: ___
