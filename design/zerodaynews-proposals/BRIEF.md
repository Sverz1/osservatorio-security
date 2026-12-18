# ZeroDayNews · brief per 3 proposte UX/UI

## Progetto
Osservatorio indipendente di notizie di cybersecurity, oggi chiamato Osservatorio Security, da rinominare ZeroDayNews.
Sito statico live (GitHub Pages), bilingue IT/EN, feed pubblici, ricerca, filtri per categoria/genere/fonte/periodo, Breaking, vicende correlate, note dell'osservatore, PoC, severity CVE, timeline verticale a destra, preferiti, tema chiaro/scuro, prompt di fix per LLM.

## Riferimenti e gusto del proprietario
- Design Apple: bordi e curve continue, materiali puliti, profondità misurata, nulla di decorativo fine a se stesso.
- Effetto vetro / Apple glass: superfici traslucide con blur e bordi luminosi sottili, ma leggibilità sempre prioritaria.
- Tutto omogeneo, pulito, ben integrato, compatto, ben organizzato, facilmente navigabile.
- Tema chiaro: rosa cipria caldo dal blog SverzBlog, `#F5D0C5` (con varianti `#F0C5B8`, `#E8B5A5` per superfici), NON copiare il design del blog (è vecchio): usare solo quel rosa come base/colore identitario del tema chiaro.
- Tema scuro: colore che rilassa l'occhio, ben integrato con lo stile e l'interfaccia. Evitare neri puri e contrasti aggressivi; scegliere una tavolozza profonda, desaturata, calma, armonizzata con il vetro.
- Testi in italiano, con qualche elemento bilingue/EN dove utile a mostrare il sistema.

## Vincoli di contenuto
Mantenere le funzioni reali del sito: ricerca, filtri, lista notizie, Breaking, CVE/severity, PoC, timeline reale per giorni (più recente in alto), fonte, note, preferiti, impostazioni, tema, lingua.
La home deve risultare compatta e immediata: si deve capire dove cercare, cosa è urgente, cosa è CVE, dove sono le fonti e come filtrare.

## Metodo
Usa la skill `breccia` (SKILL.md + references/guida.md): parti da una scena concreta, distingui le funzioni per forma, progetta il gesto successivo, aggiungi carattere in un punto solo, prova il caso scomodo (titoli lunghi, tema chiaro/scuro, giorno senza CVE).

## Output richiesto
3 direzioni distinte, ciascuna con tema chiaro e scuro, in file FigCraft nativi e anteprime PNG:
- A: Cipria Glass
- B: Newsroom Split
- C: Focus Deck
Più un README con razionale, palette token, comportamenti e limiti.
