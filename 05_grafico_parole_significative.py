"""LABORATORIO DH — Il Fiore: grafico delle parole dopo le stopword.

Questo programma funziona da solo: scarica il documento XML dal Web,
riconosce i versi <l>, conta le forme e crea un grafico a barre.
Non usa Path e non richiede un XML o un CSV già pronti.

In VS Code, installare le librerie esterne (solo se necessario):
    python -m pip install requests matplotlib

Poi eseguire il file con «Run Python File in Terminal».
"""

# 1. IMPORTIAMO LE LIBRERIE
import requests                       # Scarica il documento dal Web
import xml.etree.ElementTree as ET    # Legge la struttura XML
import re                             # Individua le parole nel testo
from collections import Counter      # Conta le occorrenze di ogni parola
import csv                            # Crea il file CSV dei risultati
import matplotlib.pyplot as plt      # Disegna il grafico


# 2. SCARICHIAMO IL TESTO DAL WEB
# Copia XML di Biblioteca Italiana: Il Fiore, identificativo bibit000213.
URL = "https://raw.githubusercontent.com/linhd-postdata/biblioteca_italiana/master/xml/bibit000213"

print("1. Scaricamento del testo...")
try:
    risposta = requests.get(URL, timeout=30)
    risposta.raise_for_status()
except requests.exceptions.RequestException as errore:
    raise SystemExit(f"Non riesco a scaricare il testo. Controlla Internet.\n{errore}")

print("   Connessione riuscita. Codice HTTP:", risposta.status_code)


# 3. LEGGIAMO L'XML E INDIVIDUIAMO I VERSI
try:
    radice = ET.fromstring(risposta.content)
except ET.ParseError as errore:
    raise SystemExit(f"Il contenuto scaricato non è un XML valido: {errore}")

versi = []
for elemento in radice.findall(".//body//l"):
    # itertext() recupera anche testo che sta dentro altri tag del verso.
    testo_verso = "".join(elemento.itertext()).strip()
    if testo_verso:
        versi.append(testo_verso)

if not versi:
    raise SystemExit("Nessun verso <l> trovato. Controlla il documento XML.")

print("2. Versi trovati:", len(versi))


# 4. CONTIAMO LE PAROLE
# Qui contiamo le forme scritte nel testo: NON stiamo lemmatizzando.
testo = " ".join(versi).lower()
parole = re.findall(r"[^\W\d_]+(?:['’][^\W\d_]+)*", testo)
print("3. Parole complessive prima del filtro:", len(parole))


# 5. ESCLUDIAMO LE STOPWORD PER STUDIARE IL LESSICO
# Queste sono parole grammaticali o molto generiche. Non sono "senza
# significato": semplicemente, per QUESTA domanda di ricerca, scegliamo
# di non visualizzarle. L'elenco è didattico, adattato al testo antico.
STOPWORDS = {
    # Articoli, preposizioni, congiunzioni
    "a", "ad", "al", "all", "alla", "alle", "allo", "ai", "agli",
    "da", "dal", "dalla", "dalle", "dallo", "de", "del", "della",
    "delle", "delli", "dei", "degli", "di", "in", "nel", "nella",
    "ne", "nello", "nei", "nelle", "per", "con", "su", "sopra", "tra", "fra",
    "e", "ed", "o", "ma", "che", "ché", "ched", "chéd", "se", "né",
    "ch'i", "ch'e", "ch'a", "ch'ella", "ch'io", "ch'ei", "ch'egli",
    "il", "lo", "la", "l", "i", "gli", "le", "un", "una", "uno",
    # Pronomi e determinanti
    "mi", "ti", "ci", "vi", "si", "sì", "me", "te", "tu", "io", "egli",
    "ella", "ei", "e'", "noi", "voi", "lor", "loro", "suo", "sua",
    "suoi", "sue", "mio", "mia", "miei", "mie", "tuo", "tua", "tue",
    "quel", "quella", "quello", "quelli", "questo", "questa", "questi",
    "queste", "chi", "cui", "ciò", "qual", "quale", "quali", "tal", "tale",
    # Verbi ausiliari e forme molto comuni
    "è", "era", "eran", "erano", "sono", "son", "sia", "siano",
    "fu", "fur", "fue", "fosse", "fossi", "essere", "stato", "stata",
    "ha", "ho", "à", "hanno", "avea", "aveva", "aver", "avere",
    # Avverbi/particelle frequenti, comprese grafie medievali
    "non", "no", "n", "sì", "ben", "bene", "più", "meno", "molto",
    "troppo", "tanto", "tutta", "tutto", "tutti", "tutte", "ogni",
    "ancora", "ancor", "già", "mai", "or", "ora", "allor", "allora",
    "quando", "quand", "come", "dove", "qui", "là", "poi", "così",
    "dunque", "pur", "pure", "sol", "solo", "senza", "sanza", "gran",
    # Alcune varianti frequenti nello specifico XML
    "lla", "lle", "llo", "ttu", "ched", "nonn", "sed", "quand",
    "vo", "po", "que", "de", "ch'", "ne'", "all'", "col", "coi",
}

# Creiamo una nuova lista: teniamo soltanto le forme non escluse.
parole_utili = []
for parola in parole:
    if parola not in STOPWORDS:
        parole_utili.append(parola)

frequenze = Counter(parole_utili)
prime_15 = frequenze.most_common(15)

if not prime_15:
    raise SystemExit("Nessuna parola rimasta dopo il filtro.")

print("4. Parole rimaste dopo il filtro:", len(parole_utili))
print("5. Le 15 forme lessicali più frequenti:")
for forma, numero in prime_15:
    print("   ", forma, "→", numero)


# 6. SALVIAMO IL CSV (CREATO DAL PROGRAMMA)
with open("frequenze_lessicali_il_fiore.csv", "w", encoding="utf-8-sig", newline="") as file:
    scrittore = csv.writer(file)
    scrittore.writerow(["parola", "occorrenze"])
    for parola, numero in frequenze.most_common():
        scrittore.writerow([parola, numero])

print("6. CSV creato: frequenze_lessicali_il_fiore.csv")


# 7. CREIAMO E MOSTRIAMO IL GRAFICO
# I dati sono gli STESSI del CSV: non stiamo usando dati preparati a mano.
forme = [forma for forma, numero in prime_15]
numeri = [numero for forma, numero in prime_15]

plt.figure(figsize=(11, 7))
plt.barh(forme[::-1], numeri[::-1])
plt.xlabel("Numero di occorrenze")
plt.ylabel("Forme del testo")
plt.title("Il Fiore — 15 forme più frequenti dopo il filtro delle stopword")
plt.tight_layout()
plt.savefig("grafico_parole_lessicali_il_fiore.png", dpi=160)
print("7. Grafico creato: grafico_parole_lessicali_il_fiore.png")
plt.show()

print("\nFine! Il grafico mostra FORME del testo, non lemmi o temi.")
print("L'elenco delle stopword è una scelta interpretativa modificabile.")
