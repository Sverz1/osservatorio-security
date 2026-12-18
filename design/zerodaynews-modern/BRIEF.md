# 0dayNews · Restyle moderno, essenziale, leggibile

## Obiettivo
0dayNews è un posto dove la community, in pochi secondi ogni giorno, deve vedere le vulnerabilità (CVE) appena scovate dalle fonti e capire cosa patchare subito.
Design moderno, essenziale, comodo per leggere le news. Niente cose ridondanti, niente decorazioni fini a se stesse, niente effetto "design contest". Usare pattern noti e collaudati (lettori di news, command bar, rail filtri, advisory feed), eseguiti bene.

## Cosa piace del sito attuale e va mantenuto
- 0dayNews "schiacciato al centro" con ampie bande nere/scure ai lati: colonna applicativa centrata e stretta, non layout a tutto schermo.
- Note/notizie chiare a cascata al centro: leggibilità immediata, una dopo l'altra.
- Evidenziare le CVE.
- Le categorie al lato piacciono, ma vanno integrate diversamente: rail laterale leggero e parte del layout, non un pannello pesante con tante scatole.
- Timeline moderna con le CVE come sempre: verticale a destra, giorni reali con il più recente in alto, tacche colorate per severity, dettaglio del giorno compatto, legenda minima.
- Tasto Macchina Zero in stile retrò pixel che spezza il resto: icona pixel originale, bordo netto squadrato, font monospace, niente vetro/blur.

## Cosa cambiare
- Restyle più minimalistico e moderno, non una rivoluzione del concetto.
- Search diversa rispetto ad adesso: semplice, centrale, moderna, con scorciatoia `/`, senza scatole pesanti.
- Design centrale leggermente diverso: stessa idea di note in cascata, ma più pulito, con CVE in evidenza (codice, severity, prodotto, punteggio, PoC/fix dove presenti) e titolo leggibile.
- Meno badge, meno icone, meno riquadri annidati, meno azioni duplicate. Ogni cosa deve servire a leggere e patchare.
- Glass solo se aiuta e con parsimonia (bordo news, ricerca), non ovunque.
- Tema chiaro: rosa cipria `#F5D0C5` e varianti `#F0C5B8`, `#E8B5A5` per le superfici chiare. Tema scuro: colore calmo e riposante, integrato, non nero puro ovunque.
- Le bande laterali nere/scure devono restare evidenti, con il contenuto centrato e stretto.

## 3 direzioni (stesso concetto, dettagli diversi, niente stravaganze)
- **M1 · Quotidiano**: feed centrale pulito a note chiare in cascata, evidenza CVE lineare, rail categorie sottile e integrato, search command bar essenziale, timeline verticale minimale. La più vicina al sito attuale.
- **M2 · Advisory**: feed costruito attorno alla riga CVE (severity + codice + prodotto + CVSS + patch/PoC), titolo e fonte subito sotto; rail categorie tipografico, search integrata nell'header, timeline moderna con dettaglio CVE compatto.
- **M3 · Reader**: massima leggibilità, colonna centrale più ariosa, CVE come etichetta laterale/inline ben visibile, rail categorie essenziale, search minimale con `/`, timeline a binario con tacche severity e focus sul giorno.

Tutte e tre: sidebar categorie a lato, feed al centro, timeline CVE a destra, bande nere/scure ai lati, note chiare a cascata, Macchina Zero pixel retrò visibile su almeno due notizie per schermata, sia chiaro sia scuro.

## Output
Cartella `/home/sverzone/zerodaynews/design/zerodaynews-modern/`:
- 3 file FigCraft: [0dayNews-M1-Quotidiano.figcraft](ZeroDayNews-M1-Quotidiano.figcraft), [0dayNews-M2-Advisory.figcraft](ZeroDayNews-M2-Advisory.figcraft), [0dayNews-M3-Reader.figcraft](ZeroDayNews-M3-Reader.figcraft)
- 2 frame 1440x1000 per file: `Chiaro` e `Scuro`
- 6 PNG: `M1-chiaro.png`, `M1-scuro.png`, `M2-chiaro.png`, `M2-scuro.png`, `M3-chiaro.png`, `M3-scuro.png`
- `README.md` con scelte, palette, verifica e limiti
- `genera.py` se utile
