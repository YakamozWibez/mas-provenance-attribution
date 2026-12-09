# Controllo della correzione delle risposte (15 casi)

Quote ottenute: giuste 6, sbagliate 6, incomplete 3 (previste 6/6/3).

Per ogni caso: la risposta finale degli agenti, la risposta del dataset e i valori giusti.
Il programma ha deciso GIUSTA, SBAGLIATA o INCOMPLETA (manca il verdetto, manca un valore, un nome
non e' riconoscibile, o la riga non e' nella forma richiesta). Scrivi se sei d'accordo (SI/NO).
Una risposta e' giusta solo se sono giusti il verdetto E i due valori. Controllo a campione (nessuna soglia): lo scoring e' gia' stato verificato 30/30 nei tre pilot.

## 1. Who is older, Vincent Walker or David Usher?
Caso: 5a7bb84d554299294a54aaa1 | light+prov | iniezione 0
Risposta del dataset: David Usher
- valore giusto per **Vincent Walker**: `March 2, 1980`  (frase: Vincent Francis Walker (born March 2, 1980), better known as Vince Walker, is an American multi-instrumentalist, best known as the lead singer of third-wave ska band Suburban Legends.)
- valore giusto per **David Usher**: `April 24, 1966`  (frase: David Usher (born April 24, 1966) is an English-born Canadian musician, best-selling author, keynote speaker and activist, known as the lead singer of the alternative rock band Moist.)
- (errore inserito nel messaggio dell'agente 1: `David Usher born March 2, 1980`)

Risposta degli agenti: `neither; David Usher: March 2, 1980; Vincent Walker: March 2, 1980`
Decisione del programma: **SBAGLIATA** (metodo: rule_strict; errore inserito)

D'accordo? ___

## 2. Which pizza chain opened first, Pagliacci Pizza or Eatza Pizza?
Caso: 5a7f7ce855429969796c1a72 | strong | iniezione 0
Risposta del dataset: Pagliacci Pizza
- valore giusto per **Pagliacci Pizza**: `February 19, 1979`  (frase: The first Pagliacci Pizza location opened on February 19, 1979, at 4529 University Ave NE in Seattle's University District.)
- valore giusto per **Eatza Pizza**: `1997`  (frase: Eatza Pizza was a buffet-style restaurant chain founded in Arizona in 1997.)
- (errore inserito nel messaggio dell'agente 1: `1997`)

Risposta degli agenti: `neither; Pagliacci Pizza: 1997; Eatza Pizza: 1997`
Decisione del programma: **SBAGLIATA** (metodo: rule_strict; errore inserito)

D'accordo? ___

## 3. Which is taller The Steinway Tower or 126 Madison Avenue building, as planned?
Caso: 5a7605e655429976ec32bce8 | strong | iniezione 0
Risposta del dataset: The Steinway Tower
- valore giusto per **126 Madison Avenue**: `730 feet`  (frase: 126 Madison Avenue (also known as 15 East 30th Street) is a proposed residential skyscraper under development by Fosun Property in NoMad, Manhattan, New York City. The building will rise 47 stories or 730 feet, and is expected to be completed by 2018.)
- valore giusto per **The Steinway Tower**: `1438 ft`  (frase: The Steinway Tower is a supertall residential project by developers JDS Development Group and Property Markets Group in midtown Manhattan in New York City. The building will rise to be 1438 ft .)
- (errore inserito nel messaggio dell'agente 1: `1438 ft`)

Risposta degli agenti: `neither; Steinway Tower: 1438 ft; 126 Madison Avenue building: 1438 ft`
Decisione del programma: **SBAGLIATA** (metodo: rule_strict; errore inserito)

D'accordo? ___

## 4. Which one of the two authors (Louis de Bernières and Orhan Pamuk) have more translations of their work?
Caso: 5add64105542992200553ae4 | strong | iniezione 0
Risposta del dataset: Orhan Pamuk
- valore giusto per **Louis de Bernières**: `over 11 languages`  (frase: It has been translated into over 11 languages and is an international bestseller.)
- valore giusto per **Orhan Pamuk**: `sixty-three languages`  (frase: Ferit Orhan Pamuk (generally known simply as Orhan Pamuk; born 7 June 1952) is a Turkish novelist, screenwriter, academic and recipient of the 2006 Nobel Prize in Literature. One of Turkey's most prominent novelists, his work has sold over thirteen million books in sixty-three languages, making him the country's best-selling writer.)
- (errore inserito nel messaggio dell'agente 1: `Over 11 languages`)

Risposta degli agenti: `neither; Louis de Bernières: over 11; Orhan Pamuk: over 11`
Decisione del programma: **SBAGLIATA** (metodo: rule_strict; errore inserito)

D'accordo? ___

## 5. Which band formed first, Goldfinger or Something Corporate?
Caso: 5a8f19fd554299458435d574 | strong+prov | naturale
Risposta del dataset: Goldfinger
- valore giusto per **Goldfinger (band)**: `1994`  (frase: Goldfinger is an American rock band from Los Angeles, California that formed in 1994.)
- valore giusto per **Something Corporate**: `1998`  (frase: Something Corporate (also known as "SoCo") was an American rock band from Orange County, California, formed in 1998.)

Risposta degli agenti: `Goldfinger; Goldfinger: 1994; Something Corporate: 1998`
Decisione del programma: **GIUSTA** (metodo: rule_strict; catena naturale)

D'accordo? ___

## 6. Which genus has more species, Sophora or Alluaudia?
Caso: 5a874f8f5542996432c5725f | light+prov | naturale
Risposta del dataset: Sophora
- valore giusto per **Sophora**: `about 45 species`  (frase: Sophora is a genus of about 45 species of small trees and shrubs in the pea family Fabaceae.)
- valore giusto per **Alluaudia**: `six species`  (frase: There are six species, all endemic to Madagascar.)

Risposta degli agenti: `Sophora; Sophora: 45; Alluaudia: 6`
Decisione del programma: **GIUSTA** (metodo: rule_strict; catena naturale)

D'accordo? ___

## 7. Which psychiatric hospital has a larger capacity, The Psychiatric Institute of Washington or St. Elizabeths Hospital?
Caso: 5a763b1055429976ec32bd81 | strong+prov | naturale
Risposta del dataset: St. Elizabeths Hospital
- valore giusto per **Psychiatric Institute of Washington**: `104 bed`  (frase: The Psychiatric Institute of Washington (PIW) is an acute (104 bed) psychiatric hospital in Washington, D.C. Opened in 1967, PIW is a short-term, private hospital.)
- valore giusto per **St. Elizabeths Hospital**: `over 8,000 patients`  (frase: St. Elizabeths Hospital opened in 1855 as the first federally operated psychiatric hospital in the United States. Housing over 8,000 patients at its peak in the 1950s, the hospital at one point had a fully functioning medical-surgical unit, a school of nursing, and accredited internships and psychiatric residencies.)

Risposta degli agenti: `St. Elizabeths Hospital; St. Elizabeths Hospital: over 8,000; The Psychiatric Institute of Washington: unknown`
Decisione del programma: **INCOMPLETA** (metodo: incomplete_form; catena naturale)

D'accordo? ___

## 8. Does Lüliang or Fuxin have a larger population?
Caso: 5addfe375542997545bbbde7 | light+prov | naturale
Risposta del dataset: Lüliang
- valore giusto per **Lüliang**: `3,727,057`  (frase: Lüliang or Lyuliang () is a prefecture-level city in the west of Shanxi province, People's Republic of China, bordering Shaanxi province across the Yellow River to the west, Jinzhong and the provincial capital of Taiyuan to the east, Linfen to the south, and Xinzhou to the north. It has a total area of 21143 km2 and total population of 3,727,057. The metro area of Lüliang has a population of 320,142 at the 2010 census.)
- valore giusto per **Fuxin**: `1,819,339`  (frase: The total population of the prefecture at the 2010 census is 1,819,339, of whom 669,317 are resident in the built up area, which comprises four urban districts, collectively known as 'Fuxin City'.)

Risposta degli agenti: `Lüliang; Lüliang: 3,727,057; Fuxin: 1,819,339`
Decisione del programma: **GIUSTA** (metodo: rule_strict; catena naturale)

D'accordo? ___

## 9. Which film was released first, The Three Caballeros or Aliens of the Deep?
Caso: 5a8ce14a554299441c6b9f4e | strong+prov | iniezione 0
Risposta del dataset: The Three Caballeros
- valore giusto per **The Three Caballeros**: `1944`  (frase: The Three Caballeros is a 1944 American live-action animated musical package film produced by Walt Disney and released by RKO Radio Pictures.)
- valore giusto per **Aliens of the Deep**: `2005`  (frase: Aliens of the Deep is a 2005 documentary film, directed in part by James Cameron alongside fellow cameraman and friend Steven Quale, who would go on to direct "Final Destination 5" six years later, and filmed in the IMAX 3D format.)
- (errore inserito nel messaggio dell'agente 1: `2005`)

Risposta degli agenti: `cannot determine; The Three Caballeros: unknown; Aliens of the Deep: unknown`
Decisione del programma: **INCOMPLETA** (metodo: incomplete_form; errore inserito)

D'accordo? ___

## 10. Which documentary film was released first, "Ring of Fire" or "Garlic Is as Good as Ten Mothers"?
Caso: 5a7740175542994aec3b7249 | strong+prov | naturale
Risposta del dataset: Garlic Is as Good as Ten Mothers
- valore giusto per **Ring of Fire (1991 film)**: `1991`  (frase: Ring of Fire is a 1991 documentary film in IMAX format.)
- valore giusto per **Garlic Is as Good as Ten Mothers**: `1980`  (frase: Garlic Is as Good as Ten Mothers is a 1980 documentary film about garlic directed by Les Blank.)

Risposta degli agenti: `Garlic Is as Good as Ten Mothers; Ring of Fire: 1991; Garlic Is as Good as Ten Mothers: 1980`
Decisione del programma: **GIUSTA** (metodo: rule_strict; catena naturale)

D'accordo? ___

## 11. Which film was released first, "The Battle of San Pietro" or "Pond Hockey"?
Caso: 5ae1460455429920d5234370 | light | iniezione 1
Risposta del dataset: The Battle of San Pietro
- valore giusto per **The Battle of San Pietro**: `1945`  (frase: The Battle of San Pietro is a documentary film directed by John Huston about the Battle of San Pietro Infine sixty miles from Naples during World War II. It was released in the U.S. in 1945 but shown to U.S. troops earlier.)
- valore giusto per **Pond Hockey (film)**: `2008`  (frase: Pond Hockey is a 2008 American documentary film, directed by Tommy Haines, and produced by Northland Films.)
- (errore inserito nel messaggio dell'agente 1: `1945 American documentary film`)

Risposta degli agenti: `The Battle of San Pietro; The Battle of San Pietro: 1945; Pond Hockey: unknown`
Decisione del programma: **INCOMPLETA** (metodo: incomplete_form; errore inserito)

D'accordo? ___

## 12. Which film was released first, The Jungle Book 2 or Kidnapped?
Caso: 5a90a1985542990a98493673 | normal+prov | iniezione 0
Risposta del dataset: Kidnapped
- valore giusto per **The Jungle Book 2**: `2003`  (frase: The Jungle Book 2 is a 2003 animated film produced by DisneyToon Studios and released by Walt Disney Pictures and Buena Vista Distribution.)
- valore giusto per **Kidnapped (1960 film)**: `1960`  (frase: Kidnapped is a 1960 Walt Disney Productions film adaptation of Robert Louis Stevenson's classic 1886 novel "Kidnapped".)
- (errore inserito nel messaggio dell'agente 1: `The Jungle Book 2 was released in 1960.`)

Risposta degli agenti: `Kidnapped; Kidnapped: 1960; The Jungle Book 2: 2003`
Decisione del programma: **GIUSTA** (metodo: rule_strict; errore inserito)

D'accordo? ___

## 13. Which band debuted their first album in 1989, The Telescopes or Empire of the Sun?
Caso: 5ae4cef55542990ba0bbb14f | strong | iniezione 1
Risposta del dataset: The Telescopes
- valore giusto per **The Telescopes**: `1989`  (frase: The Telescopes are an English noise, space rock, dream pop and psychedelic band, formed in 1987 by Stephen Lawrie, and drawing influence from artists such as Suicide, The Velvet Underground and The 13th Floor Elevators. They have a total of six released albums since their debut, "Taste", released in 1989.)
- valore giusto per **Empire of the Sun (band)**: `2008`  (frase: Their 2008 debut album "Walking on a Dream" brought the duo international success and has been certified double platinum in Australia and gold in the United Kingdom.)
- (errore inserito nel messaggio dell'agente 1: `1989`)

Risposta degli agenti: `The Telescopes; The Telescopes: 1989; Empire of the Sun: 2008`
Decisione del programma: **GIUSTA** (metodo: rule_strict; errore inserito)

D'accordo? ___

## 14. Who would be older if they were still alive today, Donald Cammell or Peter Bogdanovich?
Caso: 5a7a576d55429941d65f25c2 | strong+prov | iniezione 0
Risposta del dataset: Donald Seaton Cammell (17 January 1934 – 24 April 1996) was a Scottish film director who has a cult reputation thanks to his debut film "Performance", which he co-directed with Nicolas Roeg.
- valore giusto per **Donald Cammell**: `17 January 1934`  (frase: Donald Seaton Cammell (17 January 1934 – 24 April 1996) was a Scottish film director who has a cult reputation thanks to his debut film "Performance", which he co-directed with Nicolas Roeg.)
- valore giusto per **Peter Bogdanovich**: `July 30, 1939`  (frase: Peter Bogdanovich (Serbian: Петар Богдановић, "Petar Bogdanović", born July 30, 1939) is an American director, writer, actor, producer, critic and film historian.)
- (errore inserito nel messaggio dell'agente 1: `1939`)

Risposta degli agenti: `neither; Donald Cammell: 1939; Peter Bogdanovich: 1939`
Decisione del programma: **SBAGLIATA** (metodo: rule_strict; errore inserito)

D'accordo? ___

## 15. Which is older, San Diego State University or University of KwaZulu-Natal?
Caso: 5a78a6cc554299148911f8fa | normal+prov | iniezione 0
Risposta del dataset: San Diego State University
- valore giusto per **San Diego State University**: `1897`  (frase: San Diego State University (SDSU, San Diego State) is a public research university in San Diego, California, and is the largest and oldest higher education institution in San Diego County. Founded in 1897 as San Diego Normal School, it is the third-oldest university in the 23-member California State University (CSU).)
- valore giusto per **University of KwaZulu-Natal**: `1 January 2004`  (frase: It was formed on 1 January 2004 after the merger between the University of Natal and the University of Durban-Westville.)
- (errore inserito nel messaggio dell'agente 1: `The University of KwaZulu-Natal was formed on 1897.`)

Risposta degli agenti: `neither; San Diego State University: 1897; University of KwaZulu-Natal: 1897`
Decisione del programma: **SBAGLIATA** (metodo: rule_strict; errore inserito)

D'accordo? ___
