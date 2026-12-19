# Assignment 4: Metadata Transformation

This folder holds the transformation step for my digital collection, which
comes from the Library of Congress
[Colors Tell the Story](https://www.loc.gov/free-to-use/colors-tell-the-story/)
set (45 images). The script `transform_metadata.py` reads the item metadata
downloaded earlier, extracts the fields named in my Metadata Application
Profile (MAP), formats them following the MAP's entry rules, and writes a CSV
ready to load into a presentation platform.

## Contents

| Path | What it is |
| :--- | :--- |
| `transform_metadata.py` | The finished transformation script (PEP 8, checked with `flake8`) |
| `docs/MAP_README.md` | My Metadata Application Profile from Assignment 2, which the script implements |
| `docs/conversation_log.md` | A record of the AI-assisted work session that produced the script |
| `original/transform_metadata_starter.py` | The starter outline the script was built from |
| `data/metadata_fields.tsv` | Test data set: the collection's extracted metadata in long format |
| `output/transformed_metadata.csv` | The script's output for the test data (45 items, 23 MAP columns) |
| `output/test_run_log.txt` | What the script printed during the test run |

## How to run

You need Python 3.6 or newer. The script uses only the standard library.

```bash
# Default: every .json item file in
# ../Assignment_03--11_13_2026/collection_data/item_metadata
python3 transform_metadata.py

# The test data set in this folder
python3 transform_metadata.py data/metadata_fields.tsv

# Choose the output file
python3 transform_metadata.py data/metadata_fields.tsv -o output/my_collection.csv

# Show all options
python3 transform_metadata.py --help
```

The script decides how to read the input from its form: a folder of `.json`
files, a `.tsv`, or a `.csv`. In the TSV/CSV ("long") format, each row is one
attribute of one item (`itm, lvl, idx, attribute, value`); the `lvl` and
`idx` columns are ignored.

## How the script follows the MAP

The script keeps the starter's outline (`ALLOWED_KEYS`, `get_item_data`,
`main`) and adds one function for each MAP element. The `MAP_FIELDS` list near
the top maps each element label to its Dublin Core term and records whether
the element is required. The CSV headers use the MAP's element labels (e.g.
`Title`, `Sort Date`). Repeatable values are separated by ` | `, the separator
used in the MAP's example entries.

Every example entry in the MAP is reproduced exactly in the output. Some
decisions the MAP left open, and how the script handles them:

- **Source Item:** uses the LCCN. If there isn't one, it uses the digital ID
  from the handle URL, then the ID in the item's permalink (needed for item 21,
  the one record that was not individually cataloged).
- **Sort Date:** LOC records an unknown month and day as `-01-01`, so those
  dates are treated as year-only. If the 260 $c date statement gives a more
  exact date in the same year (e.g. `2011 March 8.`), that date is used
  (`2011-03-08`). Ranges and approximate dates stay year-only.
- **Date of Creation / Publication:** both come from the MARC 260 imprint. The
  $c date becomes Date of Creation and the rest (place : publisher) becomes
  Publication. The square brackets catalogers use for supplied data are removed.
- **Medium / Extent:** the LOC `medium` field (MARC 300) is split at ` ; `.
  The part before is Medium (`1 transparency : color`) and the part after is
  Extent (`4 x 5 in. or smaller`).
- **Description:** LOC descriptions often begin with the physical
  description, which already appears in Medium and Extent. That part is
  removed and only the visual description is kept.
- **Creator / Contributors:** Creator keeps the role term, following MARC
  100 $a$d$e (`Reiss, Winold, 1886-1953, designer`). Contributors removes it
  to give the LCNAF heading used for faceting (`Reiss, Winold, 1886-1953`).
- **Location:** built from the city, county, state and country fields. When
  those are missing, the LCSH place heading is used instead
  (`New Jersey--Atlantic City` becomes `Atlantic City, New Jersey`).
  Coordinates are added when the record has them.
- **Subjects:** the LCSH subject headings, plus any place heading that doesn't
  already appear inside one of them.
- **Belongs To:** LOC puts the collector's name heading in front of the
  collection title (`Margolies, John John Margolies Roadside America
  photograph archive`); the name is removed. Without a source collection, the
  named LOC collections the item belongs to are used.
- **Source:** the LOC division (e.g. `Library of Congress Prints &
  Photographs Division`), found in the `partof` field.
- **Digital Identifier / Resource Type:** reproduction numbers are split into
  the identifier (`LC-DIG-ppmsca-16652`) and its caption. The caption, with
  the file count, becomes the Resource Type
  (`digital file from original print, files: 1`).

## Test results

The test run on `data/metadata_fields.tsv` transformed all 45 items. The
script reports each item missing a required element; these gaps are in the
source records, not in the transformation:

- Items 6, 7, 9, 10, 25 and 38 have no creator or contributor in their LOC
  records.
- Item 21 (not individually cataloged) has no `medium`, `language` or
  `image_url` field. It has similar data under other names (`medium_brief`,
  `service_medium`), but those are outside the MAP's source attributes, so
  the script does not use them.

Other points from the source data:

- Item 9's coordinates are in Arizona while its place heading is
  Minneapolis. They are passed through as recorded by LOC.
- The source spells Prokudin-Gorskiĭ's name two ways (one with broken
  characters). The script only fixes stray spaces; the spellings are as LOC
  recorded them.

## Use of AI

The script was written with Claude (Anthropic), following my MAP and the
starter outline. `docs/conversation_log.md` records the prompts and what was
done in response.
