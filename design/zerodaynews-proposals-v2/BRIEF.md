# 0dayNews · 6 mutazioni UX/UI dell'organizzazione attuale

## Direttiva del proprietario
Non un redesign radicale: leggere mutazioni dell'organizzazione attuale del sito.
Mantenere la struttura laterale di adesso: sidebar filtri a sinistra con scroll proprio, colonna notizie al centro, timeline verticale a destra.
Restyle più professionale, pulito, compatto, facilmente navigabile. Le notizie devono stare al centro, essere chiaramente aggiornate e facilmente filtrabili.
La timeline deve restare quella di adesso: verticale a destra, giorni reali con il più recente in alto, tacche colorate per severity, dettaglio CVE del giorno, legenda essenziale.
Glass / Apple glass ben integrato, NON ovunque: per esempio il bordo delle news card può essere glass, la ricerca o il box Breaking attivo; il resto può usare superfici piane, hairline e profondità leggera. Non fossilizzarsi sul vetro.
Tema chiaro: rosa cipria del blog `#F5D0C5` (varianti `#F0C5B8`, `#E8B5A5`).
Tema scuro: colore calmo che rilassa l'occhio, desaturato e integrato con vetro e UI (ogni variante può avere una sua sfumatura profonda).
Testi in italiano.

## Vincoli di contenuto
Mantenere le funzioni reali: ricerca sticky, filtri sidebar (categorie, genere, fonti, periodo, Solo con PoC, scartate, preferiti), Breaking, gruppi per giorno, notizie con fonte, badge CVE severity, PoC, cuore, note, prompt fix, live/updated, lingua/tema/impostazioni, timeline reale CVE.
Le notizie restano una lista verticale centrale, non una griglia bento né un deck. Breaking può essere un blocco compatto sopra la lista, non una hero gigante.

## 6 varianti richieste (mutazioni leggere, tutte con struttura laterale attuale)
- V1 **Glass Edge**: geometria attuale, rifinitura professionale, bordo vetro sulle news card, ricerca glass, sidebar pulita; dark petrolio profondo.
- V2 **Editoriale**: titoli con grazie leggere, più gerarchia tipografica, sidebar compatta, vetro solo su ricerca e Breaking; dark grafite-blu calmo.
- V3 **Newsroom Densità**: righe compatte da sala stampa, metadata monospace, separatori hairline, vetro solo su bordo news attiva; dark ardesia.
- V4 **Apple Soft**: curve continue e pillole, sidebar in pannello vetro leggero, card news con bordo glass, ricerca morbida; dark prugna profondo.
- V5 **Carta Quiete**: quasi flat, hairline, vetro appena percepibile, massima leggibilità, timeline a righello preciso; dark salvia notte.
- V6 **Segnale**: più contrasto su Breaking e CVE, news centrate, sidebar rail compatta, vetro solo su ricerca e news in evidenza; dark blu notte.

Tutte devono mostrare chiaramente: ricerca/updated in alto al centro, filtri a sinistra, lista notizie al centro, timeline CVE a destra. Le differenze stanno in tipografia, densità, materiali, bordo vetro, palette scura, dettagli della timeline, non nella struttura portante.

## Output
Cartella `/home/sverzone/zerodaynews/design/zerodaynews-proposals-v2/`:
1. 6 file FigCraft nativi: [0dayNews-V1-Glass-Edge.figcraft](ZeroDayNews-V1-Glass-Edge.figcraft), `...V2-Editoriale.figcraft`, `...V3-Newsroom-Densita.figcraft`, `...V4-Apple-Soft.figcraft`, `...V5-Carta-Quiete.figcraft`, `...V6-Segnale.figcraft`.
2. Per ogni variante due frame 1440x1000: `Chiaro` e `Scuro`, con layer reali e modificabili.
3. 12 anteprime PNG: `V1-chiaro.png`, `V1-scuro.png`, ... `V6-chiaro.png`, `V6-scuro.png`.
4. `README.md` con differenze tra le 6 varianti, palette, scelte UX, verifica e limiti.
5. Se utile, `genera.py` per rigenerare.
