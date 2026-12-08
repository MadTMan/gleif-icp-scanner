# GLEIF ICP Scanner

Building a sales shortlist of German companies from an open register, instead of
buying a contact list.

## Why

GLEIF holds 261,747 German legal entities (measured 2026-12-08). A sales team can
work a few hundred. Closing the gap between those two numbers is what this project
is for.

The usual answer is a bought contact list: expensive, stale, and impossible to
check. GLEIF is free, published under CC0, needs no API key, and every company in
it carries a public identifier anyone can look up — so every claim below can be
verified by the person reading it.

## What it does today

| script | what it does |
|---|---|
| `01_one_company.py` | fetches one company by its LEI and prints name, legal form, city, country |
| `explore.py` | prints the key names at each level of the API response — used to find the field paths rather than guess them |
| `02_many_companies.py` | requests one page of German companies and prints status, founding date and name |
| `03_all_pages.py` | loops over pages and collects them into one list: 200 companies in four requests |

That is the data-sourcing stage. Scoring, the chart and the HubSpot upload are not
written yet — see **Not done yet**.

## The filter

| | records |
|---|---|
| all German entities | 261,747 |
| …active and operating | 234,767 |

Measured 2026-12-08 from the API's own `meta.pagination.total`.

Two filters do that, and both are applied in the request rather than in Python:

- `entity.status = ACTIVE` drops dissolved and merged entities — about 6% of the
  German register.
- `entity.category = GENERAL` keeps operating companies and drops the 11,212
  German fund vehicles, 1,688 sole proprietors, 173 government entities and 127
  branches.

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
A UG and a GmbH are very different prospects, so the scoring stage will read the
legal-form suffix in the registered name instead of trusting the code.

## Data source

GLEIF — Global Legal Entity Identifier Foundation — https://www.gleif.org/
API: `https://api.gleif.org/api/v1/`

GLEIF publishes the LEI register under CC0, which waives copyright and requires no
attribution. It is credited here by choice: naming the source is what makes the
numbers above checkable.

No scraping and no commercial registers. Company-level fields only — no officer or
contact data.

## How to run it

```
pip install -r requirements.txt
python 03_all_pages.py
```

Output (company names omitted):

```
page 1 gave 50
page 2 gave 50
page 3 gave 50
page 4 gave 50
collected in total: 200
```

## Not done yet

- **Scoring** — turn each company into a number, so the list has a top.
- **Output** — a CSV, and one chart of the score distribution.
- **HubSpot** — push the top accounts into the CRM as company records.

One known limit for later: GLEIF caps paging at
`page[size] × page[number] ≤ 10,000`, so this approach reaches 10,000 records and
no further. Going beyond that needs cursor-based paging.
