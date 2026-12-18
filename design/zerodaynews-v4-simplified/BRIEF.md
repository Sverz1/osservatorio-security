# 0dayNews · Varianti semplificate di V4 Apple Soft

## Direttiva del proprietario
La direzione scelta è **V4 Apple Soft**, ma il proprietario la vuole molto meno carica di dettagli: design moderno, molto semplice, pulito, super leggero visivamente.
Mantenere l'organizzazione attuale: sidebar filtri a sinistra, notizie al centro, timeline verticale CVE a destra, scorrimento laterale/colonne come adesso.
Tema chiaro rosa cipria `#F5D0C5` (varianti `#F0C5B8`, `#E8B5A5`). Tema scuro prugna calmo e riposante.
Glass/Apple glass ben integrato e selettivo: ad esempio bordo news glass, ricerca, dettaglio attivo. Non ovunque. Preferire superfici piane, hairline, pochissimi bordi.
Il tasto **Macchina Zero** deve restare sempre in stile retrò pixel che spezza rispetto al resto moderno: icona pixel, bordo pixel/angoli netti, font monospace/pixel, testo `Commenta su MZ` o `COMMENTA SU MZ`; usare `assets/macchinazero.svg` e lo stile `.mz-link` del sito come riferimento. Deve essere visibile su almeno due notizie in ogni variante, sia chiaro sia scuro.

## Cosa togliere / semplificare rispetto a V4
- Meno icone e avatar: niente pallini/logo fonte grandi su ogni notizia, niente doppie azioni ridondanti.
- Meno badge e chip: solo CVE/severity quando serve, PoC discreto, prompt fix secondario; il resto resta accessibile ma non urlato.
- Meno riquadri annidati: una superficie per area, bordi hairline, ombre minime.
- Sidebar più calma: voci essenziali, gruppi secondari compatti, senza decorazioni.
- Timeline come adesso ma ripulita: binario verticale a destra, più recente in alto (18 dic in cima, 17 dic sotto), tacche severity, dettaglio del 17 dicembre con al massimo 3 CVE in evidenza e conteggio totale, legenda minima. Nessun pannello gigante.
- Breaking compatto, non hero.
- Notizie al centro, aggiornamento/Live ben visibile, filtri facili da raggiungere.
- Meno nodi/layer e meno luci/riflessi: obiettivo visivo super semplice, pulito, moderno, arioso.

## 4 varianti da produrre (mutazioni leggere di V4)
- **S1 · Linea**: lista quasi piatta, separatori hairline, bordo vetro solo sulla notizia attiva/in evidenza; ricerca lineare; sidebar piana; timeline snella senza pannello; MZ pixel.
- **S2 · Bordo**: notizie in card morbide con bordo vetro sottile, senza avatar/icone decorative; ricerca a capsula; sidebar minimale; timeline compatta; MZ pixel.
- **S3 · Aria**: più spazio bianco e respiro, tipografia pulita, pochissimi badge, ricerca pillola, sidebar essenziale; timeline minimale; MZ pixel.
- **S4 · Compatta**: righe dense ma ordinate, metadati su una riga, pochi separatori, sidebar compatta; timeline compatta; MZ pixel.

Tutte devono sembrare la stessa famiglia di V4, con differenze leggere di densità e trattamento dei bordi. Non introdurre nuovi layout o componenti stravaganti.

## Output
Cartella `/home/sverzone/zerodaynews/design/zerodaynews-v4-simplified/`:
- 4 file FigCraft: [0dayNews-S1-Linea.figcraft](ZeroDayNews-S1-Linea.figcraft), [0dayNews-S2-Bordo.figcraft](ZeroDayNews-S2-Bordo.figcraft), [0dayNews-S3-Aria.figcraft](ZeroDayNews-S3-Aria.figcraft), [0dayNews-S4-Compatta.figcraft](ZeroDayNews-S4-Compatta.figcraft)
- 2 frame 1440x1000 per file: `Chiaro` e `Scuro`
- 8 PNG: `S1-chiaro.png`, `S1-scuro.png`, ... `S4-scuro.png`
- `README.md` con differenze, palette, verifica, limiti
- `genera.py` se utile
