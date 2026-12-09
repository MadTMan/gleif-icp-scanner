# GLEIF ICP Scanner

Building a sales shortlist of German companies from an open register, scoring them,
and pushing the top of the list into a CRM. No bought contact lists, no scraping.

![Score distribution](score_distribution.png)

## Why

GLEIF holds 261,798 German legal entities (measured 2026-12-09). A sales team can
work a few hundred. Closing the gap between those two numbers is what this project
is for.

The usual answer is a bought contact list: expensive, stale, and impossible to
check. GLEIF is free, published under CC0, needs no API key, and every company in
it carries a public identifier anyone can look up — so every number below can be
verified by the person reading it.

## The pipeline

```
GLEIF API  →  filter  →  score  →  rank  →  CSV  →  chart
                                     ↓
                                  HubSpot
```

| script | what it does |
|---|---|
| `01_one_company.py` | fetches one company by its LEI and prints name, legal form, city, country |
| `explore.py` | prints the key names at each level of the API response — used to find the field paths rather than guess them |
| `02_many_companies.py` | requests one page of German companies and prints status, founding date and name |
| `03_all_pages.py` | loops over pages and collects them into one list |
| `scoring.py` | the ICP rules: pure functions, no I/O, no network |
| `test_scoring.py` | 11 unit tests for those rules |
| `04_score.py` | scores 200 companies and prints the top 20 |
| `05_save_csv.py` | same, written to `scored_companies.csv` |
| `06_chart.py` | reads the CSV and draws the score distribution above |
| `07_push_hubspot.py` | creates or updates the shortlist as company records in HubSpot |

## The filter

| | records |
|---|---|
| all German entities | 261,798 |
| …active and operating | 234,817 |

Measured 2026-12-09 from the API's own `meta.pagination.total`.

Two filters do that, and both are applied in the request rather than in Python:

- `entity.status = ACTIVE` drops dissolved and merged entities.
- `entity.category = GENERAL` keeps operating companies and drops 11,212 German
  fund vehicles, 1,688 sole proprietors, 173 government entities and 127 branches.

## How the score works

Three rules, all read from fields GLEIF already returns. No extra API calls, no
guessing at data that isn't there. Maximum 100.

**Legal form, from the company's registered name — up to 50**

| form | points |
|---|---|
| AG, SE, KGaA | 50 |
| GmbH & Co. KG | 45 |
| GmbH (including `…gesellschaft mbH`) | 40 |
| KG, OHG | 25 |
| UG (haftungsbeschränkt) | 5 |
| GbR, e.K., e.V., Stiftung, eG | 0 |

**Age, from `entity.creationDate` — up to 30**

| age | points |
|---|---|
| 25 years or more | 30 |
| 15–24 years | 20 |
| 5–14 years | 10 |
| under 5 years | 0 |

**Group signal — 20, bonus only**

20 points if the name contains *Holding*, *Gruppe*, *Group* or *Beteiligung*.
It can never subtract.

## Results

Over the 200 companies sampled on 2026-12-09:

- mean score 41.8, highest 90, lowest 0
- **16 companies (8%) scored 70 or above** — the shortlist pushed to HubSpot
- 16 companies scored 0: eight partnerships (GbR / eGbR), four foundations, an
  association, a cooperative — and two whose registered name carries no
  recognisable legal-form suffix at all

Most of that group isn't a gap in the rules. It's the rules correctly refusing to
recommend a registered association to a B2B sales team. The last two are a real
miss, and the reason is in the limitations below.

## Design notes

**Filter at the source, not in the loop.** Asking for 50 records and throwing half
away in Python means page 2 no longer begins where page 1 ended. Filtering
server-side keeps "50 requested" and "50 usable" the same number.

**Paging is verified, not assumed.** `03_all_pages.py` prints the first company of
every page. Four different names proves four different slices. Counting to 200
would not — the same 50 records fetched four times looks exactly like success.

**The legal-form code is too coarse to be the signal.** GLEIF supplies an ELF code
per company. In a sample of 1,000 active German companies, 66 UGs — the
one-euro minimum-capital form — carried code `2HBR`, the same code as 577 GmbHs.
A UG and a GmbH are very different prospects, so the score reads the legal-form
suffix in the registered name instead of trusting the code.

**The scoring rules live in their own file with no I/O.** That is what makes
`test_scoring.py` possible: a test can import them without triggering a network
call. Two of those tests exist because of real bugs found while building —
a name ending in "…tag" being read as an AG, and German names written
`Verwaltungsgesellschaft mbH` with no "GmbH" in them at all.

**The HubSpot key holds two scopes.** `crm.objects.companies.read` and
`crm.objects.companies.write`, nothing else. When the score needed a custom CRM
property, the key was refused with a 403 — it cannot alter the data model — so
the property was created once by hand instead of widening the key's permissions.

**The score is a typed number, not a note.** It first went into HubSpot's
`description` field, which works and is useless: free text can't be sorted or
filtered. As a numeric property, `icp_score >= 70` is a CRM query that returns
the shortlist.

**The push is an upsert.** `07_push_hubspot.py` searches by name, updates when the
company already exists and creates when it doesn't, so re-running it doesn't
duplicate records.

## Known limitations

**The score measures a company's shape, not what it does.** A butcher's shop and a
tax advisory firm both scored 70+ and both went to HubSpot. They are correctly
scored: established GmbHs, old enough, structurally plausible. They are also not
prospects for most B2B software. GLEIF publishes no industry and no headcount, so
no change to `scoring.py` can fix this from this source alone.

**The 200 companies are not a random sample.** GLEIF returns newest registrations
first by default, so this sample skews young, which drags the age points down
relative to the register as a whole.

**Group membership is inferred from the name.** GLEIF publishes actual parent and
child relationships; this project doesn't use them yet. A keyword match on
*Holding* is a guess, not a fact.

**Reading the legal form from the name misses some cases.** `AG & Co. KG` is scored
as a plain KG; companies writing *Gesellschaft mit beschränkter Haftung* in full
score 0, about 0.4% of a 1,000-company sample; and some names carry no legal-form
suffix in the last word at all, so they score 0 regardless of what they are. The
ELF code would catch those — it is just too coarse to be trusted on its own, which
points at using both signals rather than either.

**GLEIF caps paging** at `page[size] × page[number] ≤ 10,000`. Going beyond 10,000
records needs cursor-based paging.

**`fetch_page` is duplicated** in `04_score.py` and `05_save_csv.py`. It belongs in
a shared module, the way `scoring.py` already is.

## What I'd do next

1. Use GLEIF's parent/child relationship data instead of guessing group membership
   from names.
2. Add an industry or size signal from a second open source, so the score knows
   what a company does and not only what shape it is.
3. Sample the register properly rather than taking whatever GLEIF returns first.
4. Move the shared fetching code into one module.

## Data source

GLEIF — Global Legal Entity Identifier Foundation — https://www.gleif.org/
API: `https://api.gleif.org/api/v1/`

GLEIF publishes the LEI register under CC0, which waives copyright and requires no
attribution. It is credited here by choice: naming the source is what makes the
numbers above checkable.

No scraping and no commercial registers. Company-level fields only — no officer or
contact data. `scored_companies.csv` is deliberately not committed, because some
German legal names are the names of people.

## How to run it

```
pip install -r requirements.txt
python 05_save_csv.py
python 06_chart.py
```

For the HubSpot step, create a service key with `crm.objects.companies.read` and
`crm.objects.companies.write`, add a Company property named `icp_score` of type
Number, then put the key in a `.env` file — see `.env.example`. `.env` is
gitignored.

```
python 07_push_hubspot.py
```
