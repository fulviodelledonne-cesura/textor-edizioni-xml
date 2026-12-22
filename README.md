# Textor · edizioni in TEI-XML

Testi latini medievali e umanistici pubblicati con [Textor](https://www.cesura.info/textor/), l’ambiente per edizioni critiche digitali di CESURA (Centro europeo di studi su Umanesimo e Rinascimento aragonese).

## Contenuto

- `textor/`: le edizioni originali di Textor, una per file (`<slug>.xml`). Si aggiornano dalla pagina «GitHub» di Textor quando cambia il testo approvato.
- `elenco.csv`: tutte le edizioni con fonte, autore, titolo, curatori, DOI e pagina sul sito.
- `riepilogo.json`: data dell’ultima raccolta, numero di edizioni per fonte, eventuali file non scaricati.
- **Release**: il corpus completo, un archivio `.tar.gz` per fonte (ALIM, MGH, Patrologia Latina, Corpus Corporum, Mirabile, Poeti d’Italia in lingua latina, Latin Text Archive, Textor, altre fonti).

La raccolta completa si rifà ogni mese, oppure a mano dalla scheda *Actions* («Raccolta degli XML di Textor» → *Run workflow*).

## Licenze e citazione

Ogni file dichiara nel `teiHeader` la fonte, i curatori e la licenza. Le edizioni originali di Textor hanno un DOI su Zenodo, indicato in `elenco.csv`; per le edizioni importate valgono le condizioni della fonte d’origine.
