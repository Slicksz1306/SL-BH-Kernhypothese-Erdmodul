# Masse, Energie und Stabilität: H+ gegenüber H0

19.10.2026 · Forschungsbericht v1 · wissenschaftlicher Status **PARTIAL**

Die neue Berechnungsphase liefert eine überprüfbare Bilanz, analytische
Grenzlösungen, kontrollierte numerische Referenzen und konkrete No-Go-Grenzen.
Eine reale Massenentwicklung eines hypothetischen Schwarzen Lochs im Erdkern
bleibt **UNDEFINED**. Das folgt aus fehlenden physikalischen Funktionen, nicht
aus einer numerischen Instabilität. H0 ist eine zusätzliche Hypothese; allein
das Abschalten von Hawking-Strahlung beweist keine Stabilität.

## 1. Bestand, Arbeitsumfang und Evidenz

Ausgangsbasis ist Commit c9876a25d06a37cff55278e9f8753113dc272d2f aus Draft-PR #38.
Der neue lokale Branch heißt research/hplus-hzero-mass-energy-20261019.
Alle neuen Dateien liegen ausschließlich unter research/hplus_hzero_20261019/.
Die alte Foundation, die Integration, main und der ursprüngliche dirty Checkout
werden nicht bearbeitet; diese Forschung wird nicht gepusht.

Die Bestandsaufnahme von THEORIE.md, README.md, TEST_STATUS.md und den A35-
Spezifikationen bestätigt: F1–F12, finales Q_eq, innere Energie-/Ladungsabbildung,
physikalische Einfangkerne und vollständige Transportdaten bleiben offen.
Insbesondere liefert A35 eine Schnittstellenarchitektur, keinen realen Q_eq-Solver.
Die alte Dokumentation eines negativen H+-Neutrinovergleichs ist ein projektinterner
Proxybefund und keine offizielle Super-K-Ausschlussaussage. Er wurde hier nicht neu
berechnet oder als unabhängiges Experiment bestätigt.

generated/validation.json enthält die frisch geprüften Commit-Hashes der
Ausgangsquellen, die 64 Manifest- und 332 Snapshotprüfungen, Softwareversionen,
Rechenparameter und Kontrollfehler. Der tatsächlich neu ausgecheckte Snapshot
wird zusätzlich byteweise geprüft. Sein SHA-256 bleibt
bbc4b1580a3556fc2c4e7adce7c3429127bbe86d7e05f5d118032f221d8b0190.

Die 64/64 Manifesttreffer beziehen sich auf die tatsächlichen Git-Blob-Bytes.
Der neue Windows-Checkout enthält davon zehn Dateien byteidentisch und 54
mit ausschließlich CRLF statt LF. Bei allen 54 stimmt der byteweise geprüfte
LF-normalisierte Inhalt mit dem Manifest überein; die Roh- und Blob-Hashes
sind getrennt in validation.json erfasst. Das ist kein 64/64-Rohbyte-PASS des
Worktrees. Diese Git-Checkout-Darstellung wird nicht umgeschrieben; der gesamte
eingefrorene Snapshot bleibt dagegen auch im Worktree 332/332 byteidentisch.

## 2. Welche Masse und welche Energie?

M bezeichnet im isolierten stationären Referenzfall den gravitativen
Schwarzschild-Massenparameter, nicht bloß die Summe eingefangener Ruhemasse.
E_BH = M c² enthält bereits die dem Loch zugeführte Gesamtenergie. Alle Leistungen
müssen dieselbe Zeitkoordinate, Bezugsfläche und Rotverschiebungskonvention haben.
Im quasi-stationären asymptotisch flachen Referenzfall verwenden wir die Energie
und Zeit bei Unendlich. Im Erdkern braucht es eine explizite lokale Matchingfläche
und die Umrechnung zum globalen Energiehaushalt; ein separat additiver ADM-Wert
für das eingebettete Loch darf nicht einfach vorausgesetzt werden.

Für ein ruhendes, neutrales, nichtrotierendes Loch mit aufgelöster Außenbilanz:

    c² dM/dt = P_in - P_H - P_other
    dE_out/dt = P_H + P_other
    dE_res/dt = -P_in
    d(M c² + E_out + E_res)/dt = 0.

P_in ist der Nettoenergiefluss, der tatsächlich dem Loch zugerechnet wird.
Restmasse, kinetische Energie, Bindung und ausgetragene Akkretionsstrahlung
müssen konsistent zugeordnet werden. Bei einem äußeren Kontrollvolumen kommt
eine Speicherableitung dE_shell/dt hinzu. Außerhalb des Horizonts abgestrahlte
Bindungsenergie darf nicht zugleich in einem reduzierten P_in und erneut in
P_other abgezogen werden. Neutrinos aus Hawking-Emission gehören in P_H;
Neutrinos aus umgebender Materie nur in die entsprechende Außenbilanz.

Bei Bewegung gilt E²=M²c⁴+p²c² und daher
c² dM/dt = gamma [dE/dt - v·dp/dt]. Die einfache skalare Gleichung gilt im
momentanen Ruhesystem bzw. bei vernachlässigbarem Rückstoß. Zusätzlich erforderlich:

    dp/dt = Impulszufluss - Impulsabfluss + äußere Kräfte
    dJ/dt = Drehimpulszufluss - Drehimpulsabfluss + äußere Drehmomente
    dQ/dt = Summe_s q_s dotN_s,in - Summe_s q_s dotN_s,out.

Im isotropen neutralen Referenzmodell verschwinden mittlere Impuls- und
Drehimpulsflüsse durch Symmetrie; das ist kein Test anisotroper oder stochastischer
Rückstöße. Q=J=0 ist gesetzt. Rotierende/geladene Evolution ist nicht berechnet.
Die stationäre Hauptsatzrelation
d(Mc²) = kappa c²/(8 pi G) dA + Omega_H dJ + Phi_H dQ [S3]
ist eine Kompatibilitätsbedingung, keine zusätzliche doppelt zu addierende Leistung.
Globales Energieerhalten erfordert in GR einen definierten stationären Rahmen
oder eine passende quasi-lokale Bilanz; lokal gilt die kovariante Erhaltung.
Unitarität/Informationserhaltung folgt nicht aus einer geschlossenen Energiebilanz.

## 3. H+, Hawking-Herleitung und H0

Für das 4D-Schwarzschild-Loch r_s=2GM/c² und kappa=c⁴/(4GM). Die semiklassische
QFT-Rechnung vergleicht einlaufende und auslaufende Feldmoden einer Kollapsgeometrie.
Die exponentielle Beziehung der Nullkoordinaten erzeugt Bogoliubov-Koeffizienten
mit thermischem Verhältnis; daraus folgt k_B T_H = hbar kappa/(2 pi c) und somit
T_H=hbar c³/(8 pi G k_B M) [S1]. Dies ist eine Herleitungsskizze, kein neuer
Beweis der vollständigen QFT-Rechnung. Voraussetzungen sind ein regulärer
Anfangszustand, Horizontgeometrie, QFT auf gekrümmtem Hintergrund und langsam
veränderliche Rückwirkung. Der Endzustand bei Planckmasse wird damit nicht bestimmt.

Die volle Emission lautet schematisch, einschließlich Teilchenarten/Partialwellen,

    P_H = Summe_s,l,m integral_(E>=m_s c²) dE/(2 pi hbar)
          E Gamma_slm(E;M,Q,J)
          / [exp((E-m hbar Omega_H-q_s Phi_H)/(k_B T_H))-(-1)^(2 spin_s)].

Entartungen sind in der Summe enthalten. Emissionsströme für Q und J benötigen
dieselben Spektren mit q_s bzw. m hbar statt E. Rotation, Ladung, Superradianz,
Teilchenschwellen und Rückwirkung sind deshalb kein universeller konstanter Faktor.
Page [S2] illustriert, warum die reine Schwarzkörperform nicht die vollständige
Teilchenleistung liefert. Hier fehlen ein geprüfter artspezifischer Spektralsolver
und seine Schwellenbehandlung: **volle Standardmodell-Leistung/Lebensdauer UNDEFINED**.

Die geschlossene numerische Referenz verwendet ausdrücklich die Näherung

    P_BB = sigma_SB (4 pi r_s²) T_H⁴ = A_BB / M²
    sigma_SB = pi² k_B⁴/(60 hbar³ c²)
    A_BB = hbar c⁶/(15360 pi G²)
    alpha_BB = A_BB/c² = hbar c⁴/(15360 pi G²)
    P_H,ref = f A_BB/M², f zeitlich konstant.

Die Integration der idealen Planck-Energiedichte und der isotrope Flussfaktor c/4
liefern sigma_SB. Das Einsetzen von r_s und T_H liefert den Koeffizienten oben;
dies wird im Test unabhängig nachgerechnet. f=1 ist ein idealisiertes
Schwarzkörper-Referenzmodell, **kein SM-Bestwert und keine beobachtete Leistung**.
f=0,5/1/2 testet Faktor-zwei-Empfindlichkeit und ist kein physikalisches
Konfidenzintervall. Auch f=1 darf bei MeV-/GeV-Temperaturen nicht als vollständige
Emission interpretiert werden. Die Tabellen skalieren bei konstantem f exakt;
bei realem f(M) muss das Integral neu berechnet werden.

H0 setzt ausschließlich P_H=0; in einer erweiterten Q,J-Rechnung müssten auch die
zugehörigen Hawking-Ströme entfallen. Sonstige explizit definierte Entladungs-,
Extraktions- und Wechselwirkungskanäle bleiben erhalten. H0 lässt sich nicht bei
unveränderten Voraussetzungen aus Standard-Horizont-QFT herleiten. Als
phänomenologische Gegenhypothese ist es mathematisch formulierbar; eine
fundamentale und thermodynamische Begründung fehlt. Absorption bei willkürlich
fehlender Emission verlangt insbesondere eine Prüfung des detaillierten
Gleichgewichts. H0 wird hier nicht als bereits konsistente Ersatztheorie bezeichnet.

## 4. Dimensionen, Gültigkeit und Einfangquerschnitt

Mit SI-Basiseinheiten ergeben sich [P]=kg m² s^-3, [P/c²]=kg s^-1,
[A_BB]=kg³ m² s^-3, [alpha_BB]=kg³ s^-1, [T_H]=K und [r_s]=m.
Die Exponenten werden symbolisch im Test geprüft.

Die Massen 10^8 bis 10^15 kg sind ein diagnostisches Lograster um die Projektmassen
10^11 und 4,82–5,49·10^11 kg, kein zulässiges Entstehungs- oder Messintervall.
Alle liegen weit oberhalb m_P≈2,1764·10^-8 kg. Der Code verweigert Werte unter
10^6 m_P als vorsichtige Rechengrenze, nicht als hergeleitete scharfe Physikgrenze.
Er stoppt Trajektorien außerhalb M/M0 in [0,5;2]. Reale Spektralschwellen,
geometrische Rückwirkung, externe Krümmung und Materialantwort bleiben separat
zu prüfen. Kein Verlauf wird bis M=0 oder in eine unbekannte Planck-Endphase gerechnet.

Allgemein benötigt man mit einer auf Zahlendichte normierten Impulsverteilung

    P_in = Summe_s integral d³p F_s(p) v_rel sigma_cap,s(p,Q,J,Medium) E_to_BH,s.

In einer Grenzflächenbeschreibung ist stattdessen der einlaufende Phasenraumfluss
mit P_cap,s in [0,1] zu integrieren. Dies sind alternative Beschreibungen; sie
dürfen nicht doppelt als Zufuhr addiert werden. Im dichten Medium fehlen hier
F_s, P_cap,s, Energiepartition und Screening-Matching. Daher kein numerischer
Erdkern-Einfangquerschnitt.

Nur als klassische Grenzformeln für isolierte geodätische Testteilchen gelten
sigma_gamma=27 pi G²M²/c⁴ im hochfrequenten Photonengrenzfall und
sigma_massiv≈16 pi G²M²/(c²v²) für langsame ungebundene Punktteilchen.
Die zweite Form folgt aus dem marginal gebundenen kritischen spezifischen
Drehimpuls 4GM/c und b_crit≈4GM/(cv). Sie ist weder pi r_B² noch ein Fe-Kern-
Capturegesetz. Wellenlängen, Partialwellen, Zielstruktur, Korrelation und Coulomb-
Screening können die Übertragung verhindern.

Bondi [S5] liefert unter stationären sphärischen Gasannahmen
dotM=4 pi lambda rho_infty (GM)²/c_s³. Erforderlich sind unter anderem
Kn=ell_mfp/r_B <<1, mikroskopische Skalen <<r_B, eine passende EOS,
hinreichend schnelle Relaxation, passende Randbedingungen und geringe
Drehimpulsbarriere. r_B größer als der Atomabstand beweist Kn<<1 nicht.
Im festen inneren Kern fehlen zusätzlich Fließ-/Schmelz-/Festigkeitsgesetze.

Die neue Skalenrechnung bei M=10^11 kg, Projekt-rho=13088,5 kg/m³,
Projekt-c_eff=10435,5 m/s und rein illustrativem T=6000 K ergibt:

| Größe | Wert | Aussage |
|---|---:|---|
| r_s | 1,4852·10^-16 m | 4D-Schwarzschildgeometrie |
| r_B=GM/c_eff² | 6,1289·10^-8 m | äußerer Supply-Proxy |
| idealer Fe-56-Abstand | 1,9224·10^-10 m | aus (56u/rho)^(1/3), keine Mischungs-EOS |
| hbar/sqrt(3 m_Fe k_B T) | 6,9371·10^-13 m | illustrative ionische Wellenlänge |
| klassisches b_crit,Fe | 5,4474·10^-11 m | Punktteilchengrenze, kein gemessener Querschnitt |
| ell_mfp und Kn | UNDEFINED | keine passende Transportclosure |

Die Wellenlänge übersteigt r_s, liegt aber unter b_crit. Deshalb kann man aus
lambda/r_s allein weder jeden klassischen Beitrag ausschließen noch vollständige
geometrische Absorption bestätigen; Partialwellen und innere Struktur entscheiden.
Elektronen sind im dichten Kern zudem entartet und nicht einfach mit derselben
klassischen thermischen Geschwindigkeit zu behandeln. Der Übergang r_B=Abstand
liegt in dieser Illustration bei 3,14·10^8 kg; er ist kein universeller Regimewechsel.

## 5. Analytischer H+/H0-Vergleich

Im isotropen Vakuum mit Q=J=0, P_in=P_other=0 und konstantem f:

    H+: M(t)=[M0³-3 f alpha_BB t]^(1/3)
    H0: M(t)=M0
    t(M0 -> q M0) = M0³(1-q³)/(3 f alpha_BB), 0<q<1.

H0 ist in diesem Modell neutral, nicht asymptotisch stabil: Eine kleine Änderung
von M bleibt bestehen. Die formal unendliche Dauer beschreibt nur das idealisierte
Vakuummodell, keine nachgewiesene Lebensdauer in Materie. Die oft zitierte
Fortsetzung M0³/(3 f alpha_BB) bis Null ist mathematische Extrapolation und wird
hier nicht als physikalische Lebensdauer ausgegeben. Bei variablem alpha(M)
lautet die Vakuumzeit integral_(Mf)^M0 M²/alpha(M) dM.

Für die zweite **konditionale Zufuhrreferenz** wird P_in=a M² c² explizit
vorgegeben; P_other=0. a ist kein behaupteter Erdkernkoeffizient. Es gilt

    H+: dotM=a M²-f alpha_BB/M²
    H0: dotM=a M²; M=M0/(1-a M0 t).

Bei a>0 hat H+ M_eq=(f alpha_BB/a)^(1/4), aber
d(dotM)/dM|eq=4 a M_eq>0: der skalare Fixpunkt ist instabil. H0 wächst bei jedem
a>0 in diesem Modell; die formale Polstelle ist außerhalb der zugelassenen
Rechendomäne. In beiden Varianten sind a, f, M0, Integrator, Zeitgitter und
Anfangsreserven identisch. Die tatsächlich resultierenden Zuflüsse unterscheiden
sich später, weil sie von M abhängen; identische Gesetze bedeuten nicht identische
zeitabhängige Leistungswerte.

Allgemein ist für F=(P_in-P_other-P_H)/c² ein skalares Gleichgewicht nur bei
F=0 und F_M<0 lokal anziehend. Bei P_H=A_BB f(M)/M² gilt
F_M=[P_in'-P_other'-A_BB f'/M²+2 A_BB f/M³]/c².
Kopplung an Q,J,T und Materialspeicher verlangt die Eigenwerte des vollständigen
Jacobioperators; die skalare Bedingung allein genügt dann nicht. H0 ändert das
Vorzeichen dieser Stabilitätsprüfung nicht automatisch zum Guten.

## 6. Numerische Resultate und Genauigkeit

Die Tabellen enthalten Rechenwerte mit zusätzlichen Stellen zur Reproduktion;
die folgende Auswahl ist sinnvoll gerundet. P und t_1/2 sind **BB-Referenzwerte
für f=1**, keine Standardmodell-Gesamtleistung bzw. reale Lebensdauer.
T_H ist die semiklassische H+-Temperatur; in H0 wird daraus keine thermische
Emissionsleistung abgeleitet.

| M0 [kg] | k_B T_H [MeV] | P_BB [W] | Zeit bis M0/2 [Jahre] | H0-Vakuum |
|---:|---:|---:|---:|---|
| 10^8 | 1,0573·10^5 | 3,5616·10^16 | 2,3323 | M konstant |
| 10^10 | 1057,3 | 3,5616·10^12 | 2,3323·10^6 | M konstant |
| 10^11 | 105,73 | 3,5616·10^10 | 2,3323·10^9 | M konstant |
| 5·10^11 | 21,145 | 1,4246·10^9 | 2,9153·10^11 | M konstant |
| 10^12 | 10,573 | 3,5616·10^8 | 2,3323·10^12 | M konstant |
| 10^15 | 0,010573 | 356,16 | 2,3323·10^21 | M konstant |

Insbesondere darf die große Halbierungszeit bei 5·10^11 kg nicht als aktualisierte
SM-PBH-Überlebensvorhersage gelesen werden. Zusätzliche Teilchenarten und
Greybody-Faktoren verändern den Koeffizienten und seine Massenabhängigkeit.

Mit x=M/M0, s=t alpha_BB/M0³ und beta=a M0⁴/alpha_BB lautet die ODE
dx/ds=beta x²-f/x² bzw. beta x². Für M0=10^11 kg werden beta=0;0,25;1;2
bei f=1 bis s=0,2 mit 400 identischen RK4-Schritten untersucht.
Das sind 8 gepaarte Einzelverläufe, keine acht physikalisch bestätigten Szenarien.
Im Vakuum ergibt sich am Ende x_H+=0,7368063, x_H0=1. Bei beta=2 hat H0
x=1,6666667. Die Kurven, Leistungen und integrierten Energien stehen vollständig
in generated/trajectories.csv.

![Massenvergleich](generated/mass_comparison.png)
![Leistung und relative Unterschiede](generated/power_and_difference.png)
![Konditionale Wachstumsgrenze](generated/conditional_growth_boundary.png)

Die letzte Grafik benutzt den vorgegebenen Koeffizienten a statt einer erfundenen
Dichte-zu-Einfang-Abbildung. Sie zeigt Wachstum/Masseverlust, keinen Nachweis
stabiler Erdkernbereiche. PNG und exportierbare SVG liegen nebeneinander vor.

Die Vakuum-Endfehler bei 20/40/80/160 Schritten betragen ungefähr
4,66·10^-9 / 3,01·10^-10 / 1,92·10^-11 / 1,21·10^-12.
Die beobachtete Fehlerreduktion nähert sich dem Faktor 16 der vierten Ordnung.
Analytischer H0-Kontrollfall, Koeffizientenableitung und unabhängiges DOP853-
Verfahren kontrollieren die Rechnung zusätzlich. Die maximale DOP853-Abweichung
liegt bei rund 3·10^-12 in x; der Energieresidual bei rund 1,5·10^-15 in M0 c².
Letzterer ist ein diskreter Bilanztest einer linearen Invariante und allein kein
Beweis korrekter Physik. Analytische und unabhängige Integratorkontrollen sind
deshalb zusätzlich erforderlich. Die exakten Laufwerte stehen in validation.json.

Elf neue Tests prüfen Dimensionen, Koeffizienten, Skalen, Paaridentität,
Konvergenz, Energiebilanz, instabiles Gleichgewicht und Fehler-/Domänengrenzen.
Der getrennte alte 212-Test-Lauf ist in generated/collider_regression.txt
protokolliert; er ersetzt keine physikalische Validierung dieser neuen Modelle.

## 7. Unsicherheit und Empfindlichkeit

Bei festen anderen Parametern: P_H proportional f M^-2 G^-2,
t_q proportional M0³ G²/f und M_eq proportional (f/a)^(1/4) G^-1/2.
Die relative Standardunsicherheit von G beträgt rund 2,25·10^-5; ihr Beitrag
zu P und t beträgt rund 4,49·10^-5. Das ist nur Konstantenunsicherheit.
Es gibt weder eine quantifizierte Unsicherheit von a noch eine begründete
Verteilung von f für das Erdkernmodell. Deshalb kein Gesamtfehlerbalken,
keine Monte-Carlo-Wahrscheinlichkeit und keine künstliche Glaubwürdigkeitsspanne.
Für kleine unabhängige Parameterfehler könnte man Varianzen der logarithmischen
Ableitungen addieren; hier fehlen dafür die benötigten Verteilungen/Kovarianzen.

Die bewusst entworfene Sensitivität f=0,5/1/2 bei beta=0,25 und s=0,1 liefert
x_H+=0,9729963 / 0,9140547 / 0,7661561. H0 bleibt in allen drei gepaarten
Fällen x=1,0256410. Das demonstriert die isolierte Wirkung des Emissionsterms.
Es rechtfertigt keinen dieser Faktoren als realistische SM-Normierung.
Nahe der Separatrix kann eine kleine Parameteränderung das Vorzeichen von
dotM wechseln; mit einer festen Wachstums-/Verlustklassifikation ist dort
besonders vorsichtig umzugehen.

## 8. Erdmodell und sonstige Verluste

Der innere Kern ist ein Festkörper, der äußere Kern flüssig. Druck, Zusammensetzung,
Temperatur, elastische Antwort und Transport unterscheiden sich; PREM allein
liefert keine mikroskopische Absorptions- oder elektrische Closure [S7].
Die Projekt-Zentrumsreferenz nennt etwa 364 GPa und 13,09 g/cm³. 6000 K in der
Skalenrechnung ist ein deklarierter Illustrationswert. Die experimentgestützte
Extrapolation 6230±500 K für reines Eisen an der inneren Kerngrenze [S8] ist
keine genaue Temperatur des Zentrums und ersetzt keine Mischungsthermodynamik.

Für H+ ist im untersuchten Massenscan die Temperatur viel höher als diese
Materialskala. Gleichheit T_H=6000 K ergäbe formal M≈2,04·10^19 kg, außerhalb
des untersuchten Projektbereichs; sie beweist weder ein Energiegleichgewicht
noch Stabilität. Absorptionsspektren, Wärmetransport und Rückwirkung fehlen.
Eine mögliche Strahlungsheizung könnte Pin verändern und muss in H+ mit derselben
Materialphysik wie in H0 gekoppelt werden. Das derzeitige vorgegebene Reservoir
enthält diese Selbstkonsistenz ausdrücklich nicht.

| Effekt | Relevanz und erforderliche Ergänzung |
|---|---|
| Festigkeit, Schmelzen, Nachströmung | Innerer Kern: kein idealer Bondi-Gasfluss ohne Materialgesetz. |
| Flüssiger Transport | Äußerer Kern: Massen-/Wärme-/Drehimpulstransport und Randzufuhr nötig. |
| Rotation | Spezifischer Drehimpuls, Kreisbahnradius j²/(GM), viskoser/magnetischer Abtransport; bei Kerr zusätzlich J-Dynamik. |
| Elektrische Kopplung | dQ/dt, Screening, Q_bullet ungleich Q_m; diskrete Ladungszustände bei kleinen Q. |
| Elektromagnetische Extraktion/Entladung | Nur mit Rotations-/Feldenergie bzw. geladener Geometrie und berechneten Raten; nicht pauschal null in H0. |
| Gravitationswellen | Zeitabhängige nichtkugelsymmetrische Störung/Bahnbewegung erforderlich; statisches isoliertes Schwarzschildmodell strahlt nicht klassisch. |
| Teilchen-/Paarprozesse | QED-Felder, Zustand und Energiequelle prüfen; nicht mit bereits bilanziertem Hawking-Abfluss doppelt zählen. |
| Achsenneigung ~23,44° | Orientierung zur Ekliptiknormalen [S9], kein sin/cos-Faktor der lokalen sphärischen Akkretion. |
| Präzession, Nutation, Mond-/Sonnengezeiten | Spätere zeitabhängige Drehmomente, Gezeitentensoren und äußere Randbedingungen; relative Größe/Zeitskala erst berechnen. |

Die reduzierte Rechnung setzt P_other=0 nur wegen ihrer expliziten neutralen,
nichtrotierenden, isotropen und störungsfreien Bedingungen. Das gilt nicht als
Bestimmung von P_other für ein reales eingebettetes Objekt. Ein vollständiges
Geodynamo- oder Erdmodell wurde nicht gestartet.

## 9. CERN: Produktion, Lebensdauer und Messung getrennt

13,6 TeV entsprechen höchstens 2,4244·10^-23 kg Gesamt-Schwerpunktsenergie/c²,
nur 1,114·10^-15 der 4D-Planckmasse. Die partonische Energie ist zusätzlich kleiner.
Ein 4D-semiklassisches Loch aus der 10^8–10^15-kg-Studie lässt sich daraus
energetisch nicht erzeugen. TeV-QBH- und Extra-Dimensions-Benchmarks ändern die
zugrunde liegende Gravitation; die vorliegenden 4D-Temperaturen/Lebensdauern
dürfen nicht auf sie übertragen werden. Produktionsquerschnitt des SL-Projekts:
**UNDEFINED**, auch nach dieser Rechnung.

ATLAS EXOT-2024-32 verwendet Lepton+Jet-Endzustände bei 13,6 TeV und 164 fb^-1.
Der Abstract berichtet keinen signifikanten Überschuss und modellabhängige
95%-CL-Reichweiten bis 9,4 TeV [S10]. Das ist keine Grenze für jedes H0-Objekt.
CMS EXO-24-028 berichtet bei 13 TeV/138 fb^-1 innerhalb der geprüften Modelle
semiklassische BH-Grenzen von 8,4–11,4 TeV und String-Ball-Grenzen von
9,0–10,7 TeV [S11]. Die Sphaleron-Anteilsaussage 0,0034 gehört zu qq-Wechselwirkungen
oberhalb der nominalen 9-TeV-Schwelle; sie ist kein universeller Vorfaktor C2.
Diese Zahlen sind frische Lektüre der publizierten Abstracts, keine neue Tabellen-
oder HEPData-Abnahme. Fehlende Originaltabellen, CMS-C2 und vollständige Crosschecks
bleiben offen. Die historischen HTTP403-Belege wurden erhalten, nicht erneut erzeugt.

H+ kann unter spezifiziertem Produktions-/Spektralmodell prompte oder verzögerte
Emission liefern. H0 könnte bei echter Langlebigkeit und Ladung zu HSCP-/dE/dx-/
Flugzeit-Signaturen führen; bei neutralem schwach wechselwirkendem Verhalten kämen
fehlender Impuls oder andere Kanäle in Betracht. Keiner dieser Fälle folgt allein
aus P_H=0. N_sig=L sigma_prod BR A epsilon und die Zerfalls-/Überlebenswahrscheinlichkeit
exp[-L_det/(beta_rel gamma c tau)] verlangen separat tau, Ladungswechsel,
Materialwechselwirkung und Detektorantwort. Alle fehlen hier für das SL-Modell.

Die astrophysikalischen Tests hypothetischer stabiler TeV-Löcher bei Giddings/Mangano
[S6] sind relevante Gegenprüfungen: unter ihren Annahmen schließen beobachtete
kompakte Sterne viele rasch akkretierende Szenarien aus. Dies ist weder ein
Existenzbeleg noch ein pauschaler Ausschluss jeder primordialen Erdvariante.

## 10. Ergebnismatrix und Status

| Kriterium | H+ | H0 | Aussageebene / Unterschied |
|---|---|---|---|
| Vakuummasse | analytische konstante-f-Abnahme | konstante Masse | MATHEMATISCH innerhalb definierter ODE; numerisch kontrolliert |
| Zufuhrmodell | Wachstum oder Verlust je nach beta x⁴/f | Wachstum bei a>0 | MODELLABHÄNGIG, kein Erdkernfluss |
| Energie | M c² + emittiert - zugeführt konstant | M c² - zugeführt konstant | NUMERISCH bestätigt; keine Informationsaussage |
| Impuls/Drehimpuls | mittlere Nullflüsse im Symmetriefall | ebenso | ANALYTISCH durch Annahmen; allgemein UNDEFINED |
| Zeit bis halbe Masse | berechnet für konstant-f-Vakuum | nicht erreicht im Vakuum | keine physikalische Endlebensdauer |
| Stabilität | M_eq im aM²-Modell abstoßend | Vakuum neutral, bei a>0 Wachstum | mathematischer Befund widerspricht automatischer Stabilitätsannahme |
| Volle QFT/SM-Emission | Theorieformel bekannt, Spektralsolver fehlt | fundamental nicht hergeleitet | UNDEFINED bzw. nichtstandardmäßige Hypothese |
| Ladung/Rotation | gekoppelte Spektren/Ströme nötig | sonstige Ströme weiterhin nötig | BEIDE UNDEFINED |
| Erdkern | Capture, EOS, Transport, Rückwirkung fehlen | dieselben Lücken | BEIDE UNDEFINED |
| CERN | keine SL-Produktion/BR/Detektorantwort | zusätzlich keine begründete stabile Signatur | BEIDE UNDEFINED; fremde Benchmarks experimentell geprüft |
| Existenz/Bestätigung | nicht nachgewiesen | nicht nachgewiesen | experimentelle SL/BH-Bestätigung NONE |

Es wurde keine allgemeine physikalische Inkonsistenz jedes H0-Modells bewiesen.
Widersprüchlich wäre jedoch, H0 gleichzeitig als Folge unveränderter Standard-
Hawking-Voraussetzungen auszugeben oder semiklassische 4D-Formeln bei TeV-Massen
weit unter m_P als gültig zu verwenden. Die gefundenen Instabilitäten sind
modellbezogen; fehlende Closure ist **unbekannt**, nicht automatisch falsifiziert.

## 11. Reproduktion, Ressourcen und nächste Schritte

Vom neuen Repository-Root aus:

```powershell
python -B -m unittest discover -s research/hplus_hzero_20261019 -p 'test_*.py' -v
# Bereits vorhandene jsonschema-Umgebung fuer die unveraenderte CERN-Regression:
$env:PYTHONPATH='C:\Users\xfire\Documents\Codex\2026-10-07\files-pasted-by-the-user-sl\work\schema-prefix\Lib\site-packages'
python -B research/hplus_hzero_20261019/run_study.py
```

Der Solver und seine elf Tests benötigen nur die Standardbibliothek. Der
Studiengenerator nutzt die bereits vorhandenen NumPy-/SciPy-/Matplotlib-Versionen
aus validation.json für Kontrollintegration, CSVs und PNG/SVG. Der Generator
führt zusätzlich die ursprünglichen 212 CERN-Tests aus; hierfür muss jsonschema
mit seinen gelockten Abhängigkeiten verfügbar sein. Der oben gezeigte lokale
PYTHONPATH ist ein vorhandener Installationsort, keine portable Voraussetzung;
auf anderen Rechnern die entsprechende bereits eingerichtete Umgebung verwenden.
Keine Installation,
kein Netzwerkzugriff im Rechenprogramm, keine GPU, kein QE. Lokale CPU-Laufzeit
wird pro Durchlauf protokolliert. Ein ignorierter Matplotlib-Cache im neuen
Studienordner vermeidet globale Cacheänderungen. Ausgabe-Hashes stehen in generated/artifact_hashes.json;
dieser Katalog referenziert sich nicht selbst. Laufzeit, Testzeit und SVG-Metadaten
können zwischen Läufen variieren; numerische Tabellen sind deterministisch bei
gleicher Umgebung. Neue JSON-/CSV-/Log-/SVG-Ausgaben werden bewusst mit LF erzeugt
und über studienlokale Git-Attribute bytegetreu gespeichert. Die neuen Testlogs
werden dabei von CRLF auf LF vereinheitlicht; originale Evidenz bleibt unberührt.
Die fachliche Prüfung ist kein unabhängiges menschliches Review.

Für eine nächste physikalische Phase sind in dieser Reihenfolge nötig:

1. Ein fixes Gravitations-/H0-Modell mit Massenbereich, Q,J und thermodynamischer
   Begründung auswählen. Für 4D-H+ artspezifische Greybody-Spektren und
   Teilchenschwellen implementieren und unabhängig benchmarken.
2. Capture-/Energie-/Ladungsmatching und die passenden Materialfunktionen im
   tatsächlich benötigten Fe-Ni-Light-Element-Zustand beschaffen oder herleiten.
   Mean-free-path, Wellen- und Screeningtests müssen das verwendete Regime belegen.
3. Erst danach die gekoppelte M,Q,J,T-/Reservoir-Dynamik samt Erhaltung und
   Feedback lösen. Stationäre Nullstellen anschließend auf volle Stabilität prüfen.
4. Produktionsmodell und Detektorfaltung separat schließen; nur kompatible,
   quellenvalidierte ATLAS-/CMS-Grenzen anwenden. Kein HEPData-Ersatz durch Proxies.

**Abschließende Bewertung:** H+ und H0 unterscheiden sich in den geschlossenen
Referenzgleichungen eindeutig. Sie liefern derzeit aber keine vollständigen,
experimentell testbaren SL/Erdkern-Vorhersagen. F1–F12, A35 Physical Charge Closure
und CERN-Constraint-Abnahme bleiben OPEN; HEPData bleibt SOURCE_MISSING.
Der definierte Referenz-Rechenauftrag ist ausführbar, die reale Erdkern-/Collider-
Fortsetzung ist durch die genannten physikalischen Eingaben blockiert.
