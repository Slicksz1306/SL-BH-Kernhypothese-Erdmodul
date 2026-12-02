# Quellen und Eingangsprovenienz

Recherche: 19.10.2026. Wissenschaftliche Primärquellen und direkt dokumentierte
Software-Referenzdaten werden getrennt geführt. Keine neuen CERN-Messdaten,
keine Veränderung des eingefrorenen Evidence Stores.

| ID | Quelle | Verwendung / Grenze |
|---|---|---|
| E1 | [Dziewonski & Anderson 1981, PREM, Autorenarchiv](https://authors.library.caltech.edu/records/rjkzg-1a346), DOI 10.1016/0031-9201(81)90046-7 | Radiale seismische Referenz, keine Capture-/Materialclosure. Metadaten/Abstract gelesen. Der [Harvard-PDF-Spiegel](https://lweb.cfa.harvard.edu/~lzeng/papers/PREM.pdf) war nur initial auslesbar, Folgezugriffe liefen in Timeout; daraus wurden keine Koeffizienten übernommen. |
| E2 | [ObsPy, obspy/taup/data/prem.nd](https://raw.githubusercontent.com/obspy/obspy/master/obspy/taup/data/prem.nd) | Direkt gelesene Software-Implementierung von PREM. Die 38 numerischen Kernzeilen bei Tiefen 2891 bis 6371 km wurden als Faktenauszug transkribiert. radius_km=6371-depth_km; Reihenfolge umgekehrt; Dichte, Vp, Vs unverändert. ICB-Doppelzeile beibehalten. Keine neuen Messwerte und kein bytegetreues Archiv der gesamten Upstream-Datei. |
| E3 | [NASA Earth Fact Sheet](https://nssdc.gsfc.nasa.gov/planetary/factsheet/earthfact.html) | M_E=5.9722e24 kg, mittlerer Radius 6371 km, I/(MR²)=0.3308, siderischer Tag 23.9345 h, Obliquität 23.44°. Der dortige gerundete Kernradius 3485 km wird nicht mit dem PREM-Radius 3480 km vermischt. |
| E4 | [USGS: Age of the Earth](https://pubs.usgs.gov/gip/geotime/age.html) | 4.54 Milliarden Jahre als Zeitreferenz, nicht als Alter eines hypothetischen zentralen Objekts. |
| E5 | [Davies & Davies 2010, Earth's surface heat flux](https://se.copernicus.org/articles/1/5/2010/) | Publizierte globale Oberflächenwärmefluss-Schätzung 47±2 TW. Weder CMB-Fluss noch freies SL-Leistungsbudget; keine statistische Ausschlusskurve daraus konstruiert. |
| E6 | [Edgar 2004, Bondi-Hoyle-Lyttleton-Review](https://ned.ipac.caltech.edu/level5/March09/Edgar/Edgar2.html), [Autorenpreprint](https://arxiv.org/abs/astro-ph/0406166) | Gasfluss-Grenzfälle, nicht direkt anwendbare Festkörper-Capture-Physik. |
| E7 | [Liu & Jing 2024, Hydrogen and silicon are the preferred light elements in Earth's core](https://www.nature.com/articles/s43247-024-01450-3) | Zusammensetzungs-/Phasenabhängigkeit; modellabhängige Materialforschung, keine universelle Fe-Ni-Capturefunktion. |
| E8 | [Blesio et al. 2025, oxygen, correlations and transport](https://www.nature.com/articles/s43247-024-01947-x) | Einfluss von Mischung und elektronischen Korrelationen auf Transport. Publikationsdatum 14.01.2025, trotz 2024 in der DOI-Kennung. Keine numerische freie Weglänge aus dem Abstract abgeleitet. |
| E9 | [Constraining Earth's core composition from inner core nucleation, 2025](https://www.nature.com/articles/s41467-025-62841-4) | Thermische/Phasenhistorie ist zusätzlich erforderlich. Kein heutiger innerer Kern über die gesamte Erdalterszeit vorausgesetzt. |
| E10 | [Giddings & Mangano 2008, arXiv:0806.3381v2, Volltext](https://arxiv.org/html/0806.3381v2) | Astrophysikalische Gegenprüfung stabiler hypothetischer TeV-Löcher und Weißer Zwerge unter spezifizierten Annahmen. Nicht direkt auf die primordialen 4D-Projektmassen übertragen. |

Der E2-Link verweist auf einen beweglichen Upstream-Branch. Für diese Studie ist
der tatsächlich verwendete lokale Auszug mit SHA-256 in generated/validation.json
festgehalten; es wird kein verifizierter Upstream-Commit oder Originaldatei-Hash
behauptet. Zwei EarthScope/IRIS-Textabrufe waren über das Recherchewerkzeug nicht
abrufbar. Die verwendete alternative Quelle ist ausdrücklich die ObsPy-Datei.

Konstanten, BB-Näherung, Hawking-Grundlagen und alte Projektquellen werden aus der
unveränderten vorherigen Studie übernommen:
research/hplus_hzero_20261019/SOURCES.md und model.py, eingefroren durch
Commit 06edb1e05b7e4100447520cf74e836f3c204eb69. Die neuen Prüfungen lesen deren
Quell-/Artefakthashes erneut. HEPData SOURCE_MISSING beruht auf vorhandenen
403-Belegen; hier kein neuer Abruf und keine Umdeutung als fehlende Existenz der Daten.

Quelleninterpretation, Implementierung und Bericht wurden durch denselben Agenten
erstellt. Analytische Kontrolllösungen und ein zweiter Integrator sind unabhängige
Rechenwege, kein unabhängiges wissenschaftliches Peer-Review.
