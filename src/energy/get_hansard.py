# Counts spoken contributions in Hansard (Commons and Lords) that contain each phrase, by five-year period, and the party of the
# members who mentioned selected people and organisations. Run on 5 December 2026. Outputs: data/hansard_mentions.csv, data/hansard_party.csv
import json, urllib.parse, urllib.request, pandas as pd
API = "https://hansard-api.parliament.uk/search/contributions/Spoken.json"
TERMS = ["Dieter Helm", "Nicholas Stern", "Lord Stern", "David MacKay", "Sir Ian Wood", "Professor Kemp", "Professor Littlechild", "Walter Marshall", "Chris Stark", "Michael Grubb",
         "Paul Ekins", "Professor Newbery", "Professor Underhill", "Fatih Birol", "Climate Change Committee", "Committee on Climate Change", "Offshore Energies UK", "Oil and Gas UK",
         "Oil and Gas Authority", "North Sea Transition Authority", "Carbon Tracker", "Stern Review", "Wood Review", "Cost of Energy Review", "Skidmore review",
         "maximising economic recovery", "dash for gas", "energy profits levy", "Clean Power 2030", "Rosebank", "net zero", "energy security", "Climate Change Act", "North Sea oil"]
BINS = [(1970, 1974), (1975, 1979), (1980, 1984), (1985, 1989), (1990, 1994), (1995, 1999), (2000, 2004), (2005, 2009), (2010, 2014), (2015, 2019), (2020, 2026)]
def search(term, start=None, end=None, take=1, skip=0):
    p = {"queryParameters.searchTerm": f'"{term}"', "queryParameters.take": take, "queryParameters.skip": skip}
    if start: p["queryParameters.startDate"] = f"{start}-01-01"; p["queryParameters.endDate"] = f"{end}-12-31"
    with urllib.request.urlopen(API + "?" + urllib.parse.urlencode(p), timeout=60) as r: return json.loads(r.read())
counts = {t: [search(t, a, b)["TotalResultCount"] for a, b in BINS] for t in TERMS}
pd.DataFrame(counts, index=[f"{a}-{b}" for a, b in BINS]).T.to_csv("data/hansard_mentions.csv", index_label="term")
GROUPS = {"Dieter Helm": ["Dieter Helm"], "Nicholas Stern": ["Lord Stern", "Nicholas Stern"], "David MacKay": ["David MacKay"], "Sir Ian Wood": ["Sir Ian Wood"],
          "Stephen Littlechild": ["Professor Littlechild"], "Walter Marshall": ["Walter Marshall"], "Chris Stark": ["Chris Stark"], "Carbon Tracker": ["Carbon Tracker"],
          "Fatih Birol": ["Fatih Birol"], "Alex Kemp": ["Professor Kemp"], "Offshore Energies UK": ["Offshore Energies UK"]}
MAP = {"Con": "Con", "Lab": "Lab", "Lab/Co-op": "Lab", "LD": "LD", "SNP": "SNP", "Green": "Green", "GP": "Green", "CB": "Crossbench", "Non-Afl": "Other", "PC": "Other", "DUP": "Other"}
out = []
for name, terms in GROUPS.items():
    seen = {}
    for t in terms:
        skip = 0
        while True:
            j = search(t, take=100, skip=skip)
            for r in j["Results"]: seen[r["ContributionExtId"]] = r
            skip += 100
            if skip >= j["TotalResultCount"] or not j["Results"]: break
    c = dict.fromkeys(["Con", "Lab", "LD", "SNP", "Green", "Crossbench", "Other"], 0); coded = 0
    for r in seen.values():
        a = r.get("AttributedTo") or ""; party = a[a.rfind("(") + 1:-1] if a.endswith(")") else ""
        if party in MAP: c[MAP[party]] += 1; coded += 1
    out.append({"name": name, "total": len(seen), "coded": coded, **c})
pd.DataFrame(out).to_csv("data/hansard_party.csv", index=False)
