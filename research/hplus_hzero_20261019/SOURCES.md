# Quellenregister – 19.10.2026

Diese Quellen dienen Theorie, Konstanten und Einordnung. Es wurden keine neuen
experimentellen Tabellen in den eingefrorenen CERN-Snapshot importiert. Weblektüre
ist keine neue Rohdatenabnahme. Die lokalen Ausgangsdokumente und ihre Commit-Byte-
Hashes stehen in generated/validation.json. Alle externen Links wurden im aktuellen
Arbeitsgang aufgerufen oder über den offiziellen/primären Datensatz geprüft.

| ID | Primärquelle und Version | Verwendung / Grenze |
|---|---|---|
| S1 | S. W. Hawking, *Particle creation by black holes*, CMP 43 (1975), [DOI](https://doi.org/10.1007/BF02345020) | Semiklassische Temperatur und Teilchenerzeugung; keine experimentelle Bestätigung. Verlagsabstract gelesen. |
| S2 | D. N. Page, *Particle emission rates from a black hole: Massless particles from an uncharged, nonrotating hole*, PRD 13 (1976), [DOI](https://doi.org/10.1103/PhysRevD.13.198) | Artspezifische Emission statt universeller Schwarzkörperleistung; Abstract gelesen, historische Gesamtkoeffizienten nicht als heutige SM-Closure übernommen. |
| S3 | Bardeen, Carter, Hawking (1973), *The four laws of black hole mechanics*, [Originalpaper](https://projecteuclid.org/journals/communications-in-mathematical-physics/volume-31/issue-2/The-four-laws-of-black-hole-mechanics/cmp/1103858973.pdf) | Stationäre erste Hauptsatzrelation; keine vollständige dynamische Erdkernbilanz. |
| S4 | NIST, [CODATA 2022 Konstantentabelle](https://physics.nist.gov/cuu/Constants/Table/allascii.txt), [2022 Auswertung](https://physics.nist.gov/cuu/pdf/JPCRD2022CODATA.pdf) | G, h, c, k_B, e, u; Konstantenunsicherheit getrennt von Modellunsicherheit. |
| S5 | H. Bondi (1952), *On spherically symmetrical accretion*, [Originalpaper](https://adsabs.harvard.edu/pdf/1952MNRAS.112..195B) | Sphärische stationäre Gasakkretion; keine unkontrollierte Übertragung auf Festkörper oder Wellen-Capture. |
| S6 | Giddings & Mangano (2008), [arXiv:0806.3381v2](https://arxiv.org/abs/0806.3381v2), [Volltext](https://arxiv.org/html/0806.3381v2) | Hypothetische stabile TeV-Löcher, subatomare/makroskopische Regime und astrophysikalische Grenzen; nicht identisch mit dem primordialen Erdprojekt. |
| S7 | Dziewonski & Anderson (1981), PREM, [offizielles Modellportal](https://data.earthscope.org/app/products/portal/emc_model_viewer.html?id=EMC-PREM) | Seismische Referenzstruktur. Zahlen dieser Studie stammen aus der bereits versionierten Projektquelle THEORIE.md, nicht aus einer neu abgenommenen PREM-Tabelle. |
| S8 | Anzellini et al. (2013), *Melting of iron at Earth's inner core boundary based on fast X-ray diffraction*, [Originalabstract](https://pubmed.ncbi.nlm.nih.gov/23620049/) | 6230 ± 500 K als extrapolierte Reineisen-Schmelztemperatur an der ICB; weder genaue Kernzentrumstemperatur noch Fe-Ni-Mischungs-EOS. |
| S9 | NASA, [Earth Fact Sheet](https://nssdc.gsfc.nasa.gov/planetary/factsheet/earthfact.html), [Orbitalzyklen](https://science.nasa.gov/science-research/earth-science/milankovitch-orbital-cycles-and-their-role-in-earths-climate/) | Ungefähr 23,44° Obliquität; Orientierung relativ zur Bahnnormale, kein lokaler Akkretionsfaktor. |
| S10 | ATLAS EXOT-2024-32, [arXiv:2604.19495v2](https://arxiv.org/abs/2604.19495v2), PLB 881 (2026) 140849 | Lepton+Jet, 13,6 TeV, 164 fb^-1, ausgewählte QBH-Benchmarks bis 9,4 TeV; Abstract frisch geprüft, kein H0-Recast. |
| S11 | CMS EXO-24-028, [arXiv:2604.10732v2](https://arxiv.org/abs/2604.10732v2), JHEP 08 (2026) 098 | 13 TeV, 138 fb^-1, semiklassische BH-/String-Ball-/Sphaleron-Suchen; Abstract frisch geprüft, keine fehlenden Tabellen ersetzt. |

Lokale Referenzbasis: c9876a25d06a37cff55278e9f8753113dc272d2f.
PR #38 wurde am 19.10.2026 read-only als offen/Draft mit genau diesem Head und
Basis 9670f0b280c593077d1469b35ef4e90a6fd9a8c1 bestätigt.
Historische HEPData-403-Belege: outputs/HEPDATA_RETRIEVAL_DIAGNOSIS.md,
Abrufe vom 18.10.2026; in dieser Studie kein neuer Abrufversuch.

Keine zitierte Publikation liefert die im Projekt fehlenden Fe-Ni-Light-Element-
Capture-, Transport- und Matchingfunktionen vollständig. Lokale Modellzahlen sind
keine Messwerte. Quellen- und Implementierungsprüfung erfolgten durch denselben
Agenten; ein unabhängiges physikalisches Peer-Review bleibt ausstehend.
