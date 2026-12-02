# H0/H+: Akkretion, Langzeitstabilität und Erdmodell

19.10.2026 · Forschungsphase 2 · wissenschaftlich **PARTIAL**

**Kernaussage:** Mit der derzeitigen physikalischen Spezifikation ist weder die
langfristige Existenz eines zentralen SL nachgewiesen noch ein allgemeiner
Ausschluss hergeleitet. Reale Akkretion, Lebensdauer und seismische Signatur sind
für H0 und H+ **UNDEFINED**. Berechnet wurden reproduzierbare Grenzfälle,
notwendige bedingte Schranken und ein Kontrollmodell ohne SL. Diese sind kein
Nachweis eines physikalisch realisierten stabilen Bereichs.

Technischer Zusatzbefund: Die neuen 13, vorherigen 11 und CERN-212 Tests bestehen.
Von 26 zusätzlichen Root-CI-Tests bestehen 25; einer ist durch temporäre
Verzeichnisrechte blockiert. Daher **kein uneingeschränktes technisches PASS**.

## 1. Tatsächliche Ausgangsbasis und Arbeitsgrenzen

Vor Beginn wurden der saubere Forschungsbranch und Commit
06edb1e05b7e4100447520cf74e836f3c204eb69 überprüft. Die 11 alten Forschungstests
und 212 CERN-Tests wurden neu ausgeführt. Alte Quellen-/Ergebnis-Hashes,
64 Integrationsmanifest-Git-Blobs und 332 eingefrorene Artefakte waren konsistent.
Es bestanden keine ungesicherten Änderungen in diesem Worktree.
Die vorhandenen Rechenergebnisse waren damit reproduzierbar
abgeschlossen, ihre wissenschaftlichen Grenzen blieben unverändert bestehen.

Neuer Branch: research/h0-hplus-earth-accretion-20261019, im bereits isolierten
Worktree. Änderungen ausschließlich unter research/earth_accretion_20261019/.
Keine Änderung an PR #38, main, Original-Checkout, Foundation, alten Studien,
historischen Manifesten oder eingefrorenen Daten. Kein Push und kein Merge.

Der Snapshot bleibt FROZEN_PARTIAL mit SHA-256
bbc4b1580a3556fc2c4e7adce7c3429127bbe86d7e05f5d118032f221d8b0190.
Die ursprüngliche Windows-EOL-Darstellung der übrigen alten Dateien bleibt erhalten.

## 2. Definition der drei Vergleichsmodelle

- **Ohne SL:** PREM-basierte radiale Kernreferenz, keine zentrale Zusatzmasse,
  kein BH-Einfang, keine BH-Emission. Gewöhnliche radiogene Energie, Abkühlung und
  Phasenprozesse sind damit nicht null; hier kein vollständiges thermisches Erdmodell.
- **H+:** 4D, neutral, nichtrotierend im reduzierten Rechenzweig; Hawking-Emission
  theoretisch berücksichtigt. Numerisch nur die explizite konstante-f-BB-Referenz
  der vorigen Phase. Vollständige Teilchen-/Greybody-Spektren weiterhin nicht implementiert.
- **H0:** derselbe Referenzfall mit ausschließlich abgeschaltetem Hawking-Term.
  Sonstige Energie-, Ladungs- und Drehimpulskanäle werden dadurch nicht verboten.
  H0 ist eine phänomenologische Zusatzhypothese, keine aus unveränderter Standard-
  Horizont-QFT hergeleitete Ersatztheorie. Ihre fundamentale Begründung fehlt.

Anfangsmassen, Zufuhrgesetze, Zeitgitter, Integratoren und Randannahmen sind in
jedem tatsächlich berechneten H0/H+-Paar identisch. Ein gegebenes Zufuhrgesetz
führt wegen der unterschiedlichen Massenentwicklung nicht zu identischem Pin(t).

## 3. Masse-Energie-Bilanz und Erhaltung

M ist der gravitative Massenparameter, nicht nur die eingefangene baryonische
Ruhemasse. Im ruhenden quasi-stationären Referenzfall, mit einheitlicher Zeit-
und Rotverschiebungskonvention, gilt

    c² dM/dt = P_hor,in - P_H - P_other
    dE_ext/dt = -P_hor,in + P_H + P_other - P_escape + P_external,in
    d(Mc²+E_ext)/dt = P_external,in - P_escape.

Die zweite Zeile umfasst Materie, Felder, Bewegung und innere Energie außerhalb
des Lochs. In einem eingebetteten GR-System muss diese Aufteilung an einer
definierten quasi-lokalen Kontrollfläche erfolgen; ein separater ADM-Wert für
das Loch im Erdinneren ist nicht einfach vorausgesetzt. Bei schwacher äußerer
Krümmung kann man lokal matchen, benötigt aber die Transformationskonvention.

Die Energie einfallender Materie enthält Ruhe-, Bewegungs- und Wechselwirkungs-
beiträge. Bindungsenergie, die vorher draußen abgestrahlt wird, zählt nicht
nochmals zur über den Horizont transportierten Energie. Eine reduzierte
Aufnahmeeffizienz und derselbe außerhalb abgegebene Betrag dürfen nicht zweimal
abgezogen werden. Die detaillierte Energiepartition fehlt für Kernmaterie.

Bei Bewegung folgt aus E²=M²c⁴+p²c²:

    c² dM/dt = gamma (dE/dt - v·dp/dt).

Ferner erforderlich: dp/dt aus Flüssen/Kräften, dJ/dt aus Flüssen/Drehmomenten,
dQ/dt aus speciesaufgelösten Ein-/Ausströmen. Im neutralen isotropen Referenzfall
sind mittlere Vektorflüsse null; Rückstoßfluktuationen und allgemeine Rotation
sind damit nicht simuliert. Informationserhaltung folgt nicht aus Energiebilanz.

Insbesondere gilt **dM_BH/dt nicht gleich dM_Erde/dt**: Die Aufnahme bereits
vorhandener Erdmaterie ist primär eine Umverteilung. Nur Energie-/Materieflüsse
über die äußere Systemgrenze ändern die Gesamtbilanz entsprechend. Ein Argument
gegen das Modell allein aus einer angeblich fortwährend zusätzlich erzeugten
Erdmasse wäre daher unzulässig.

## 4. PREM-Kontrolle und Materialgrenzen

Die Quellen E1–E10 sind in SOURCES.md verzeichnet. prem_core_excerpt.csv enthält
38 Kernstützpunkte der direkt gelesenen ObsPy-PREM-Implementierung [E2], in Radius
umgerechnet, mit einseitigen Werten an der inneren Kerngrenze. Dies ist ein
Referenzmodell-Auszug, keine neue Messreihe. Dichte wird innerhalb jeder Phase
linear interpoliert; der ICB-Sprung wird nicht überglättet. Kein Mantelprofil,
keine Anisotropie-/Dämpfungsinversion und keine EOS wurden nachgebildet.

| Ort | Radius km | rho g/cm³ | Vp km/s | Vs km/s |
|---|---:|---:|---:|---:|
| Zentrum | 0 | 13.08848 | 11.26220 | 3.66780 |
| ICB innen | 1221.5 | 12.76360 | 11.02827 | 3.50432 |
| ICB außen | 1221.5 | 12.16634 | 10.35568 | 0 |
| CMB kernseitig | 3480 | 9.90349 | 8.06482 | 0 |

Das Original-Softwareprofil hat auf der Mantelseite der CMB eine andere Dichte
(5.56645 g/cm³). Diese Grenzseite wird nicht in die Kerninterpolation gemischt.
Die Differenz zwischen Projekt-Zentrumswert 13.0885 und tabelliertem 13.08848
ist Rundung, keine neu nachgewiesene geophysikalische Abweichung.

Mit dm/dr=4 pi r² rho und g=Gm/r² wird der Standardkern integriert. Für eine
lineare Dichte A+Br ist die Segmentmasse exakt

    Delta m = 4 pi [A(r_hi³-r_lo³)/3 + B(r_hi⁴-r_lo⁴)/4].

Eine unabhängige adaptive Quadratur kontrolliert diese Integration. Das Ergebnis
des interpolierten Auszugs ist M_core≈1.93947e24 kg. Dies ist keine neue Schätzung
der Gesamtmasse der Erde. Die Hydrostatik

    P(r)-P(CMB)=integral_r^CMB rho(s) G m(s)/s² ds

ergibt im Zentrum ungefähr 228.24 GPa **oberhalb** des CMB-Drucks. Ohne unabhängig
festgelegten CMB-Anker wird kein absoluter Zentraldruck ausgegeben. Die
Quadraturgenauigkeit ist nicht die Unsicherheit des PREM-Modells.

![Kontrollprofil](generated/earth_control.png)

PREM bestimmt keine Temperatur, chemische Potentiale oder mikroskopischen
Absorptionsraten. Reineisen ist nicht gleich Fe-Ni-Leichtelement-Gemisch [E7].
Transport hängt auch von Mischung und elektronischen Korrelationen ab [E8].
Die Phasen-/Temperaturhistorie muss zusätzlich festgelegt werden [E9]; heutige
Festkörpereigenschaften über 4.54 Gyr konstant fortzuschreiben wäre unbegründet.

## 5. Akkretion: Was ist herleitbar, was nicht?

Im kinetischen Grenzfall ist ein energiegewichteter Fluss nötig:

    P_hor,in = Summe_s integral d³p F_s(p) v_rel sigma_cap,s E_hor,s.

F_s ist auf Zahlendichte normiert; sigma_cap benötigt Wellen-/Partialwellen-
absorption, Q/J, Materialkorrelationen und Zielstruktur. Für entartete Elektronen
ist eine klassische Maxwell-Verteilung nicht hinreichend. Ein alternative
Kontrollflächenform verwendet die einlaufende Verteilung und Absorptions-
wahrscheinlichkeiten. Beide Beschreibungen dürfen nicht additiv doppelt zählen.

Eine konsistente Versorgung verlangt außerdem die äußere Kontinuitätsgleichung,
Reservoir-/Temperaturentwicklung, Transport und Randzufuhr. Eine heuristische
Minimumwahl aus Bondi- und geometrischer Rate ist noch kein hergeleitetes Matching.

| Ansatz | Erforderliche Voraussetzungen | Ergebnis für reale Kernmaterie |
|---|---|---|
| Bondi: 4 pi lambda rho (GM)²/c_s³ | stationäres sphärisches Fluid, EOS, Kn=ell/r_B<<1, relaxierende Materie, Randzustand, kleiner Drehimpuls | Nicht freigegeben: Kn, EOS/Flussmatching und Feedback fehlen; innerer Kern zusätzlich Festigkeit/Schmelzen. |
| BHL: etwa 4 pi rho (GM)²/(c_s²+v_rel²)^(3/2) | Gasströmung, räumlich weitgehend homogener Fernbereich, definierte Machzahl/Wake; Normierung modellabhängig [E6] | Kein reales Zahlenresultat; Bewegung und Materialgesetz fehlen. |
| pi r_s² | reine Geometrie | Kein allgemeiner Einfangquerschnitt; Fokussierung und Wellenabsorption ignoriert. |
| langsame klassische Testteilchen: 16 pi G²M²/(c²v²) | isoliertes neutrales Loch, ungebundene Punktteilchen, geodätischer Grenzfall | Grenzformel, keine Fe-Kern-Capturefunktion. |
| hochfrequente Photonen: 27 pi G²M²/c⁴ | geometrische Optik | Nicht ungeprüft auf niederenergetische Ionen/Elektronen übertragbar. |

Der langsame Punktteilchengrenzfall folgt aus kritischem spezifischem Drehimpuls
4GM/c, also b_crit≈4GM/(cv). Für M=1e11 kg ist r_s≈1.49e-16 m; diese Skala
liegt unter typischen Kerndimensionen. Die vorige Studie zeigt zusätzlich,
dass eine illustrative ionische Wellenlänge größer als r_s, aber kleiner als
b_crit sein kann. Keine dieser einzelnen Ungleichungen liefert vollständige
Absorption oder ein pauschales Verbot aller klassischen Außenbeiträge.

Die neuen Regime-Tabellen berechnen r_B und Teilchenabstand aus den jeweiligen
PREM-Referenzwerten für Zentrum, äußere ICB und CMB. Dabei ist
c_eff²=Vp²-4Vs²/3 nur ein Bulk-/Supply-Proxy. ell_mfp, Kn und reale Capture-Rate
bleiben null/UNDEFINED. Ein aus r_B/Teilchenabstand ableitbarer großer Wert
beweist weder eine kurze freie Weglänge noch die Gültigkeit von Bondi am Horizont.

## 6. Langzeitresultate und notwendige Schranken

Die 32 diagnostischen Anfangsmassen reichen von 1e8 bis 1e15 kg und enthalten
die Projektwerte 4.82e11,5e11,5.49e11 kg. Zeitpunkte: eine Sekunde, ein Jahr,
1e3,1e6,1e9 und 4.54e9 Jahre [E4]. Keine Entstehungswahrscheinlichkeit abgeleitet.

### 6.1 Vakuumreferenz

Für P_in=P_other=0 und konstantes f gilt

    H+: M³=M0³-3 f alpha_BB t; alpha_BB=hbar c⁴/(15360 pi G²).
    H0: M=M0.

Wie zuvor keine Extrapolation bis Null/Planck-Endzustand. Der ausgewertete Zweig
stoppt bei M=M0/2. Unterhalb dieser Ausgabegrenze steht UNDEFINED, nicht
PHYSICALLY_EXCLUDED oder nachgewiesen verdampft. Kleine Verluste werden mit
log1p/expm1 berechnet, damit eine Sekunde bei großer Masse nicht numerisch null wird.

| Anfangsmasse | H0 nach 4.54 Gyr | H+ nach 4.54 Gyr, BB f=1 |
|---:|---:|---:|
| 1e11 kg | 1e11 kg | außerhalb des freigegebenen Halbmassenausgabefensters |
| 5e11 kg | 5e11 kg | 4.9771856e11 kg; Verlust etwa 0.4563% |
| 1e12 kg | 1e12 kg | 9.9943192e11 kg; Verlust etwa 0.05681% |

Die Bedingung, innerhalb dieses Fensters über die Erdalterszeit zu bleiben, ist

    M0 >= [3 f alpha_BB T_E/(1-1/8)]^(1/3).

Für f=1 ergibt sich 1.24861e11 kg. Das ist eine **BB-Vakuumschranke für eine
definierte Massenfraktion**, keine reale PBH-Überlebensgrenze. Standardmodell-
Spektren verändern f(M); Akkretion und andere Verluste verändern die Bilanz.

### 6.2 Vorgegebene Zufuhr, keine reale Erdkernrate

Für H0 mit dotM=aM² ist M=M0/(1-aM0t), gültig vor der formalen Polstelle
und nur solange die ursprünglichen Reservoirannahmen bestehen. Für ein erlaubtes
Wachstum delta folgt exakt

    a <= delta / [(1+delta) M0 T].

delta=0.1 oder 1 sind entworfene Toleranzen, keine beobachteten Schranken.
Für M0=5e11 kg und delta=0.1 über T_E ist a=1.26905e-30 (kg s)^-1.
Mit demselben a und gleichem Integrator erhält man:

| Variante | M(T_E)/M0 | E_in/(M0c²) | E_H/(M0c²) |
|---|---:|---:|---:|
| H0 | 1.1000000 | 0.1000000 | 0 |
| H+ BB f=1 | 1.0953986 | 0.0995577 | 0.0041590 |

Das Reservoir ist vorgeschrieben, nicht aus Fe-Ni-Transport abgeleitet. Ein
Millionen- oder Milliardenjahresverlauf ist deswegen keine geologische Prognose.
Der allgemeine integrierte Erhaltungssatz allein begrenzt nur den Nettozuwachs:
Delta M=c^-2 integral(P_in-P_other-P_H)dt. Eine kleine Nettoänderung begrenzt
nicht automatisch die einzelnen großen, möglicherweise kompensierenden Flüsse.

Für H+ existiert im aM²-Modell M_eq=(f alpha_BB/a)^(1/4), doch
d(dotM)/dM|eq=4aM_eq>0: **UNSTABLE im skalaren Modell**. In gekoppelten Systemen
müssen alle Eigenwerte des M,Q,J,T-/Reservoir-Jacobioperators geprüft werden.

![Langzeitvergleich](generated/long_time_comparison.png)
![Bedingte Grenzen](generated/conditional_bounds.png)

## 7. Energie-/Gravitationsbeobachtungen richtig zuordnen

### Wärme

Die publizierten 47±2 TW [E5] sind der gesamte globale Oberflächenwärmefluss,
nicht ein freies Zusatzbudget und nicht der Wärmefluss allein aus dem Kern.
Sei eta der effektiv thermalisierte/oberflächenwirksame Anteil der Emission.
Nur in einer stationären, bilanzierten Näherung ohne entscheidende Speicherung
liefert eta P_H <= Q_surface eine sehr großzügige notwendige Verträglichkeits-
prüfung. Zeitverzögerter Wärmetransport oder ausströmende Neutrinos erfordern
andere Übertragungsfunktionen. eta ist hier unbekannt, nicht pauschal eins.

Im BB-Grenzfall: M>=sqrt(eta f A_BB/Q_surface). Für eta=f=1 und 47 TW beträgt
die Schwelle 2.7528e9 kg. Ein kleinerer Wert widerspricht **diesem gesamten
stationären Benchmark**, nicht automatisch jeder H+-Variante. Bei 1e11 kg ist
P_BB≈35.6 GW, etwa 0.0758% des groben Gesamtflusses; das ist kein Verträglichkeits-
beweis, keine freie Budgetzuteilung und kein bestandener Neutrinotest.
Die publizierten ±2 TW dürfen nicht ohne Hintergrund-/Fehlerkovarianz als
zulässiges exotisches Leistungsbudget umgedeutet werden.

H0 hat P_H=0, kann aber über Akkretion, Materieumordnung, Entladung und andere
definierte Prozesse Wärme erzeugen. H0 ist nicht automatisch energielos.

### Massenausgleich, äußeres Feld und Trägheitsmoment

Das aktive Projekt ersetzt normale Materie glatt, statt M_BH zusätzlich auf die
beobachtete Erdmasse zu addieren. Zur kontrollierten Illustration wird

    rho_new(r)=rho_ref(r)-M w(r),
    w(r)=105/(32 pi R³) [1-(r/R)²]² für 0<=r<=R, sonst 0,
    W(r)=Integral_0^r 4 pi s² w(s)ds

verwendet. W(R)=1; für u=r/R<1 gilt
W=(105/8)(u³/3-2u⁵/5+u⁷/7). Newtonsch folgt

    Delta g(r)=GM[1-W(r)]/r²,
    Delta I=-(2/3) M <r²>_w = -2MR²/9.

Außerhalb R ist Delta g exakt null. Eine willkürlich zusätzlich aufgesetzte
Masse ergäbe dagegen GM/r². Die neuen Tabellen halten diese Fälle auseinander.
R=10[3M/(4 pi rho_center)]^(1/3) ist ein **geometrischer Entwurf**, kein Hohlraum
und keine dynamisch gelöste Umverteilung. Seine maximale Dichteminderung beträgt
0.4375% des Zentrumswerts; Nichtnegativität wird im betrachteten Bereich geprüft.

Für M=1e11 kg: R≈1.222 km, unkompensiertes Delta g an der Oberfläche
≈1.64e-13 m/s², kompensiertes Delta g=0 außerhalb R und
Delta I/I_E≈-4.14e-22. Daraus folgt weder Messbarkeit noch physikalische Stabilität.
Eine seismische Prognose braucht die mechanisch konsistente geänderte EOS,
elastische Parameter und Normalmoden-/Wellenkernels. Der Dichteansatz allein
liefert diese nicht. Ein vorher im Projekt verworfener Hard-Cavity-Mechanismus
wird nicht wieder eingeführt.

## 8. Rotation, Entwicklungsgeschichte und Kopplung

Der lokale Relativfluss im Zentrum ist nicht die äquatoriale Rotationsgeschwindigkeit.
Im mitrotierenden Rahmen sind Coriolis- und Zentrifugalterme mit den tatsächlichen
Geschwindigkeiten einzusetzen. Ein lokaler Größenvergleich 2 Omega r_B/c_eff
steht in regime_checks.csv; klein bedeutet nur geringe Corioliswirkung über
diese angenommene Durchlaufzeit, nicht verschwindende großräumige Drehimpulszufuhr.
Eine Drehimpulsbarriere r_circ=j²/(GM) benötigt j und seinen Abtransport.

Obliquität 23.44° [E3], Präzession, Nutation, Polbewegung, Mond-/Sonnengezeiten
und mechanisch-elektromagnetische Kernkopplung gehören in Randbedingungen,
Gezeitentensoren und Drehmomente eines späteren zeitabhängigen Modells.
Kein willkürlicher sin/cos-Faktor in lokaler Akkretion. Die Erdgeschichte verlangt
zusätzlich Entstehung/Einfang, Abbremsung, Zentralisierung und Aufenthaltsdauer
des SL; Erdexistenz über 4.54 Gyr beweist nicht dessen ebenso lange Anwesenheit.

## 9. Vergleichsmatrix und Falsifizierbarkeit

| Messgröße | H0 ohne Hawking | H+ mit Hawking | Aussageebene |
|---|---|---|---|
| Reale Kernakkretion | UNDEFINED | UNDEFINED | Einfang-/Material-/Feedbackmatching fehlt |
| Vakuummasse | konstant | oben berechnete BB-Abnahme | MODEL_DEPENDENT |
| Vorgegebene Zufuhr | analytisches Wachstum | numerischer Zuwachs/Verlust | MODEL_DEPENDENT |
| Emission | Hawking exakt null; sonstige Kanäle offen | BB-Referenz; volles Spektrum offen | Kein realer Gesamtenergieverlust bestimmt |
| Stationärer Fixpunkt | Vakuum neutral, kein Attraktor | aM²-Fixpunkt UNSTABLE | mathematisch nur im jeweiligen reduzierten Modell |
| Physische Langzeitstabilität | UNDEFINED | UNDEFINED | Keine pauschale STABLE-Einstufung |
| Physische Lebensdauer | UNDEFINED | UNDEFINED | keine Erdkern-Endzustandsrechnung |
| Erdverträglichkeit | nicht bewiesen | nicht bewiesen | bedingte Wärme-/Geometrieschranken |
| Äußeres sphärisches Feld bei identischem kompensiertem M | identisch | identisch | über diese Messgröße nicht unterscheidbar |
| Hawking-Neutrino-/Photonensignal | fehlt | prinzipiell vorhanden | Spektren/Transport/Detektorfaltung fehlen |
| Unbedingter physikalischer Ausschluss | keiner abgeleitet | keiner abgeleitet | PHYSICALLY_EXCLUDED nicht vergeben |

**STABLE** erfordert spezifizierte Störungsdynamik und einen entsprechenden
Stabilitätsnachweis. **UNSTABLE** ist hier der bewiesene skalare Fixpunktbefund.
**MODEL_DEPENDENT** kennzeichnet ausgewertete Annahmen. **UNDEFINED** bedeutet
fehlende notwendige Eingaben. **PHYSICALLY_EXCLUDED** verlangt einen konsistenten
Vorwärtsvergleich mit Beobachtungen einschließlich Unsicherheiten; das liegt
für die vollständigen Projektvarianten noch nicht vor.

Beobachtbare Unterschiede sind grundsätzlich über Spektren und Materialantwort
definierbar, nicht allein über die Existenz des Terms P_H. Beispielsweise

    Ereigniszahl = Exposition * Integral Phi_nu(E) sigma_detector(E)
                   efficiency(E) dE,

mit vorheriger Produktion, Flavor-/Ausbreitungsrechnung und Untergrundvergleich.
Ein Nullresultat kann nur Parameter ausschließen, die eine hinreichend große
kontrollierte Ereigniszahl vorhersagen. Ebenso braucht Seismologie eine konkrete
Delta rho, Delta K, Delta mu und Mode-/Laufzeitantwort. Oberflächengravitation
allein ist für die exakt kompensierte sphärische Variante blind. Ein gemessenes
Wärmesignal ohne Spektral-/Herkunftsinformation trennt H0 von H+ nicht eindeutig.

Falsifizierende Daten wären: ein unvereinbarer berechneter Wärme-/Neutrinofluss;
unvereinbare Normalmoden oder Laufzeiten; fehlende vorausgesagte säkulare
Änderungen; astrophysikalische Überlebensdaten bei belegter Produktion und
Retention. Derzeit keine neue quantitative Ausschlusswahrscheinlichkeit.

## 10. Weiße Zwerge: nur Machbarkeit

Dichte und entartete Elektronen allein erlauben keinen Transfer der Fe-Ni-Rate.
C/O-Zusammensetzung, entartete EOS, Ionenzustand/Kristallisation, Transport,
Rückwirkung und mögliche Kernreaktionen benötigen eigene Modelle. Für H0 sind
Retention und Wachstum, für H+ zusätzlich Emission/Deponierung und Spektren nötig.
Beobachtetes hohes Sternalter begrenzt ein Szenario erst, wenn die Erzeugungs-
oder Anfangspopulation und der Einfang plausibel quantitativ belegt sind.
Giddings/Mangano [E10] führen diese Kette für bestimmte hypothetische stabile
TeV-Gravitationsmodelle aus; das ist ein wichtiger Gegencheck, kein pauschaler
Ausschluss aller primordialen 4D-Massen. Hier **keine Weißer-Zwerg-Akkretionsrechnung**.

## 11. Numerische Prüfungen, Fehler und Reproduktion

Neue Tests prüfen SI-Umrechnung, ICB-Sprung, Massenerhaltung, geschlossene
Wachstumsschranke, H0/H+-Trennung, Domänenstop, sehr kleine Verluste,
Deponierungsanteil, Kompensationsnormierung, äußere Gravitation, Trägheitsmoment
und ungültige Eingaben. Sie wurden zunächst gegen unimplementierte Funktionen
ausgeführt und scheiterten wie erwartet; ein exakter Float-Vergleich wurde
anschließend auf eine der Eingangspräzision angemessene Rundungstoleranz umgestellt.

RK4 bei 400 Schritten gegen DOP853: maximale Zustandsabweichung etwa 7e-14;
Energieresiduum höchstens etwa 2.3e-15 in M0c². Bei 1/2/4/8 Schritten sinkt
der Endfehler annähernd um Faktor 16. Die Reduktion wird automatisch geprüft.
Die H0-Lösung kontrolliert analytisch den vorgegebenen Zuwachs um genau 10%.
Die PREM-Segmentmassen werden unabhängig quadraturgeprüft. Keine numerische
Genauigkeit wird als Präzision realer Erdkernvorhersagen ausgegeben.
Zusätzlich werden der hydrostatische Druckgradient, die Kompensationsnormierung
und ihr zweites radiales Moment durch getrennte numerische Kontrollen geprüft.

Dimensionskontrolle: [a]=(kg s)^-1, [alpha]=kg³/s,
[Gm rho/r² dr]=Pa, [GM/r²]=m/s², [MR²]=kg m² und
[eta f A_BB/M²]=W. Die alten symbolischen Bilanztests bleiben aktiv.

Fehlerfortpflanzung bei unabhängigen kleinen Unsicherheiten erfolgt aus
logarithmischen Ableitungen: M_half proportional (f T/G²)^(1/3),
a_limit proportional 1/(M0 T), M_heat proportional (eta f/Q)^(1/2)/G.
Somit etwa Var(ln M_half)=Var(ln f)/9+Var(ln T)/9+4Var(ln G)/9,
sofern Kovarianzen fehlen; bei korrelierten Eingaben sind Kreuzterme nötig.
Die Konstantenunsicherheit ist winzig gegenüber den unbestimmten Funktionen.
f=1 und eta=1,0.1,0.01 sind Referenzen/Sensitivitätsentwürfe, keine begründeten
Wahrscheinlichkeitsverteilungen. Keine Gesamtfehlerbalken erfunden.

**Zusätzlicher technischer Blocker:** test_compatibility_grid_shape aus
test_stage3_80_f8_substructure_scan scheitert mit PermissionError beim Schreiben
in einen von tempfile.TemporaryDirectory angelegten Windows-Unterordner.
Ein minimaler Gegencheck reproduzierte dies sogar im freigegebenen Projektpfad.
Die übrigen 25 Root-CI-Tests bestehen. Kein Test entfernt, übersprungen oder
gepatcht, keine ACL/Sicherheitsrichtlinie verändert. Das vollständige Fehlerlog
steht in generated/root_ci_tests.txt. Der Generator darf nach genau diesem
bekannten Umgebungsfehler unabhängige Rechnungen ausgeben, markiert aber
all_technical_gates_passed=false und PARTIAL_ENVIRONMENT. Jeder andere Testfehler
bricht ab. Das ist keine Freigabe einer roten CI.
Der Generator-Exitcode allein ist daher kein Gesamt-CI-Gate; maßgeblich ist
zusätzlich all_technical_gates_passed in validation.json.

Reproduktion vom Repository-Root:

```powershell
$env:PYTHONPATH='C:\Users\xfire\Documents\Codex\2026-10-07\files-pasted-by-the-user-sl\work\schema-prefix\Lib\site-packages'
python -B -m unittest discover -s research/earth_accretion_20261019 -p 'test_*.py' -v
python -B research/earth_accretion_20261019/run_earth_study.py
```

Der konkrete PYTHONPATH verweist auf die vorhandene jsonschema-Installation;
auf anderen Rechnern ist eine entsprechende geprüfte Umgebung erforderlich.
Keine Installation durchgeführt. Lokale CPU, kein QE/GPU, keine Netzwerkaufrufe
im Generator. Paketversionen und Laufzeit stehen in generated/validation.json.
Neue Texte werden mit LF geschrieben; Ausgabehashes stehen ohne Selbstreferenz
in artifact_hashes.json. Zeitmessungen/SVG-IDs variieren zwischen Läufen.
Die alten Ergebnisdateien werden nicht neu erzeugt oder überschrieben.

## 12. Antworten A–D und nächste Aufgaben

**A. Unter welchen Bedingungen wäre langfristige Existenz denkbar?** Nur
bedingt: spezifizierter Gravitations-/H0-Rahmen, plausibles Entstehungs-/Einfang-
szenario, ausreichende Verweildauer, bilanzierte Aufnahme/Verluste, kontrollierte
Materialrückwirkung und Übereinstimmung mit Beobachtungen. Die Referenzrechnungen
zeigen mathematisch langlebige Grenzfälle, aber keinen realen STABLE-Bereich.

**B. Was verändert die Masse tatsächlich?** Nettoenergiefluss über den Horizont,
Hawking-Emission in H+, weitere begründete Extraktions-/Entladungskanäle und
gegebenenfalls zu bilanzierende Arbeit/Bewegung. Änderungen äußerer Materie und
deren Strahlung sind nicht automatisch Änderungen der BH-Masse. Q und J brauchen
eigene gekoppelte Flussgleichungen.

**C. Welche quantitativen Unterschiede bestehen?** Die Tabellen in Abschnitt 6:
bei 5e11 kg im BB-Vakuum etwa 0.4563% Verlust gegenüber konstantem H0 nach T_E;
im identisch vorgegebenen Zufuhrfall M/M0=1.0953986 statt 1.1. Diese Werte
quantifizieren nur die erklärten Referenzmodelle, nicht eine gemessene Erdrate.

**D. Welche Daten könnten unterscheiden oder widerlegen?** Kontrolliert gefaltete
Neutrino-/Photonenspektren, vollständige Wärmebudget-/Transportmodelle, seismische
Normalmoden/Laufzeiten und astrophysikalische Überlebensdaten mit gesicherter
Population/Retention. Momentan fehlen die zugehörigen geschlossenen Vorwärtsmodelle.

Nächste Schritte in fachlicher Reihenfolge:

1. Gravitationsmodell, Masse/Q/J, Herkunft und Aufenthaltszeit festlegen; H0
   fundamental begründen oder ausdrücklich als phänomenologischen Test führen.
2. Für H+ artspezifische Greybody-Spektren benchmarken; separate Deponierungs-
   und Detektortransportrechnung statt pauschalem eta.
3. Fe-Ni-Leichtelement-EOS, chemische Potentiale, Transport und kinetische
   Capture-/Energie-/Ladungs-Matchingkerne beschaffen bzw. herleiten.
4. Erst dann gekoppelte zeitabhängige M,Q,J,T-/Reservoirdynamik und mechanische
   Umverteilung lösen; Eigenwert-/Nichtlinearstabilität und Erdbeobachtungen testen.
5. Unabhängiges physikalisches Review; erst danach separate Weißer-Zwerg-Phase.
6. Vor technischer Gesamtfreigabe den Windows-tempfile-Berechtigungsblocker in
   einer autorisierten passenden Laufzeit lösen und alle 26 Root-CI-Tests wiederholen.

F1–F12, A35 Physical Charge Closure und CERN-Constraint-Abnahme bleiben OPEN.
HEPData bleibt SOURCE_MISSING; experimentelle SL/BH-Bestätigung NONE.
