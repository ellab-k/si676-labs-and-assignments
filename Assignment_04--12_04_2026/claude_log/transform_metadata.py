"""
OVERVIEW:
---------
At a high level, the transformation step involves the creation of code or
another implementation workflow, which will search the item metadata files
downloaded previously, extract the target fields identified in the MAP, then
write that information to a CSV for ingest or loading into a new
presentation platform.

Usage:
    python transform_metadata.py                  # JSON files in DATA dir
    python transform_metadata.py metadata.tsv     # long-format TSV/CSV
    python transform_metadata.py SOURCE -o out.csv
"""
import argparse
import ast
import csv
import json
import re
from collections import OrderedDict

# for working with local files
from pathlib import Path

ALLOWED_KEYS = [
    "collections", "contributor_names", "contributors", "created",
    "created_published", "created_published_date", "creators", "date",
    "description", "digital_id", "genre", "image_url", "language",
    "latlong", "lccn", "library_of_congress_control_number", "link",
    "location", "location_city", "location_country", "location_county",
    "location_state", "lonlat", "medium", "notes", "number_lccn",
    "other_title", "part_of_group", "partof", "place",
    "reproduction_number", "resources", "source_collection",
    "subject_headings", "title", "url", "translated_title"]

# Keys whose values are always plain strings, even when they look like a
# Python list (e.g. a created_published_date of "[1909]").
SCALAR_KEYS = {
    "created", "created_published_date", "date",
    "library_of_congress_control_number", "link", "part_of_group",
    "source_collection", "title", "url"}

# Columns in the MAP, in order: (element label, mapping, required?).
MAP_FIELDS = [
    ("Source Item", "dcterms:isFormatOf", True),
    ("Title", "dcterms:title", True),
    ("Creator", "dcterms:creator", True),
    ("Sort Date", "dcterms:date", True),
    ("Date of Creation", "dcterms:temporal", False),
    ("Location", "dcterms:spatial", False),
    ("Medium", "dcterms:medium", True),
    ("Extent", "dcterms:extent", False),
    ("Description", "dcterms:abstract", False),
    ("Language", "dcterms:language", True),
    ("Publication", "dcterms:publisher", False),
    ("Contributors", "dcterms:contributor", False),
    ("Subjects", "dcterms:subject", False),
    ("Genres", "dcterms:format", False),
    ("Notes", "dcterms:description", False),
    ("Alternate Title", "dcterms:alternative", False),
    ("Belongs To", "dcterms:isPartOf", False),
    ("Link", "dcterms:identifier", True),
    ("Source", "dcterms:source", True),
    ("Digital Identifier", "dcterms:hasFormat", True),
    ("Date of Digital Creation", "dcterms:created", False),
    ("Resource Type", "dcterms:type", False),
    ("Image", "schema:contentUrl", True),
]

# Separator for repeatable values, as used in the MAP's example entries.
SEPARATOR = " | "

MONTH_NAMES = [
    "january", "february", "march", "april", "may", "june", "july",
    "august", "september", "october", "november", "december"]
# "march" -> 3, "mar" -> 3, "sept" -> 9, ...
MONTH_WORDS = {name: i for i, name in enumerate(MONTH_NAMES, start=1)}
MONTH_WORDS.update({name[:3]: i for name, i in list(MONTH_WORDS.items())})
MONTH_WORDS["sept"] = 9

# Abbreviations whose closing period must survive end-of-string cleanup.
ABBREVIATIONS = (
    "in.", "cm.", "mm.", "ft.", "col.", "co.", "ca.", "inc.", "bros.")

# Words left in lower case when capitalizing names (after the first word).
MINOR_WORDS = {"and", "of", "the", "for", "in", "on", "at", "to", "a", "an"}
ACRONYMS = {"wpa", "fsa", "owi", "habs", "haer"}


# ---------------------------------------------------------------------------
# Reading source data
# ---------------------------------------------------------------------------

def parse_value(key, value):
    """Turn a raw string from a TSV/CSV into a Python value.

    Values exported from the LOC JSON were written as Python literals
    (lists and dicts). Those are parsed back; everything else is kept as
    a string. Empty strings and "None" become None.
    """
    if not isinstance(value, str):
        return value
    value = value.strip()
    if value in ("", "None"):
        return None
    if key in SCALAR_KEYS or value[0] not in "[{":
        return value
    try:
        return ast.literal_eval(value)
    except (ValueError, SyntaxError):
        return value


def filter_keys(record):
    """Keep only the MAP's source attributes, dropping empty values."""
    item = {}
    for key in record:
        if key in ALLOWED_KEYS:
            value = parse_value(key, record[key])
            if value not in (None, "", [], {}):
                item[key] = value
    return item


def get_item_data(filepath, file_type="json"):
    """Read item metadata and return a list of item dictionaries.

    *Accepts JSONs or CSVs/TSVs
    - json: one flat LOC item record per file.
    - csv/tsv: "long" format with one row per attribute and the columns
      itm, lvl, idx, attribute, value. The lvl and idx columns are ignored.
    """
    filepath = Path(filepath)
    if file_type == "json":
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        item = filter_keys(data)
        item["_source_file"] = filepath.name
        return [item]

    if file_type in ("csv", "tsv"):
        delimiter = "\t" if file_type == "tsv" else ","
        records = OrderedDict()
        with open(filepath, "r", encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f, delimiter=delimiter):
                record = records.setdefault(row["itm"], {})
                record[row["attribute"]] = row["value"]
        items = []
        for item_number, record in records.items():
            item = filter_keys(record)
            item["_source_file"] = "{} (item {})".format(
                filepath.name, item_number)
            items.append(item)
        return items

    raise ValueError("Unsupported file type: {}".format(file_type))


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def as_list(value):
    """Return value as a list (None -> [], scalar -> [scalar])."""
    if value is None:
        return []
    if isinstance(value, (list, tuple)):
        return list(value)
    return [value]


def first(value):
    """Return the first element of a list-like value, or the value."""
    values = as_list(value)
    return values[0] if values else None


def squash(text):
    """Collapse runs of whitespace and remove spaces before commas."""
    text = re.sub(r"\s+", " ", str(text)).strip()
    return re.sub(r"\s+,", ",", text)


def dedupe(values):
    """Remove empty values and duplicates, keeping the original order."""
    seen = set()
    result = []
    for value in values:
        if value and value.lower() not in seen:
            seen.add(value.lower())
            result.append(value)
    return result


def join(values):
    """Join repeatable values with the MAP separator."""
    return SEPARATOR.join(dedupe(values))


def strip_end_period(text):
    """Drop a final period, unless it closes an abbreviation."""
    text = text.strip()
    if text.endswith(".") and not text.lower().endswith(ABBREVIATIONS):
        text = text[:-1].rstrip()
    return text


def strip_brackets(text):
    """Remove the square brackets catalogers use for supplied data."""
    return squash(text.replace("[", "").replace("]", ""))


def capitalize_words(text):
    """Capitalize a lower-cased LOC facet value ("new york (state)")."""
    def upper(match):
        return match.group(1) + match.group(2).upper()

    words = squash(text).split(" ")
    for i, word in enumerate(words):
        if word in ACRONYMS:
            words[i] = word.upper()
            continue
        if i > 0 and word in MINOR_WORDS:
            continue
        words[i] = re.sub(r"(^|[(\-/.])([a-z])", upper, word)
    return " ".join(words)


def https(url):
    """Make protocol-relative URLs ("//www.loc.gov/...") absolute."""
    url = str(url).strip()
    if url.startswith("//"):
        return "https:" + url
    return url


def strip_relator(name):
    """Turn "Reiss, Winold, 1886-1953, designer" into an LCNAF heading.

    A relator term (MARC $e) is a final, all lower-case comma segment.
    """
    name = squash(name)
    parts = name.split(", ")
    while len(parts) > 1 and re.fullmatch(r"[a-z ]+\.?", parts[-1]):
        parts.pop()
    heading = ", ".join(parts)
    # "Sneden, Robert Knox, 1832-1918." -> drop the period after a date
    return re.sub(r"(?<=[\d-])\.$", "", heading)


def parse_repro_numbers(value):
    """Split reproduction numbers into (identifier, caption) pairs.

    Handles lists, comma separated strings, and strings where the numbers
    are run together: "LC-DIG-ds-02841 (digital file ...)LC-USZ62-..."
    """
    pairs = []
    for text in as_list(value):
        for match in re.finditer(r"([^()]+?)\s*\(([^)]*)\)", str(text)):
            identifier = match.group(1).strip().lstrip(",; ").strip()
            if identifier:
                pairs.append((identifier, match.group(2).strip()))
    return pairs


# ---------------------------------------------------------------------------
# One function per MAP element
# ---------------------------------------------------------------------------

def source_item(item):
    """dcterms:isFormatOf - LCCN, or the P&P digital ID if no LCCN."""
    for key in ("lccn", "library_of_congress_control_number",
                "number_lccn"):
        lccn = first(item.get(key))
        if lccn:
            return str(lccn).strip()
    for handle in as_list(item.get("digital_id")):
        match = re.search(r"hdl\.loc\.gov/[^/]+/(\S+)", str(handle))
        if match:
            return match.group(1)
    for key in ("url", "link"):
        match = re.search(r"/item/([^/]+)/?$", str(item.get(key, "")))
        if match:
            return match.group(1)
    return ""


def title(item):
    """dcterms:title"""
    return squash(first(item.get("title")) or "")


def creators(item):
    """dcterms:creator - MARC 100 $a$d$e style names, roles included."""
    names = [squash(n) for n in as_list(item.get("contributor_names"))]
    if not names:
        for creator in as_list(item.get("creators")):
            if isinstance(creator, dict) and creator.get("title"):
                name = squash(creator["title"])
                if creator.get("role"):
                    name = "{}, {}".format(name, creator["role"])
                names.append(name)
    if not names:
        for contributor in as_list(item.get("contributors")):
            if isinstance(contributor, dict):
                names.extend(capitalize_words(k) for k in contributor)
    return join(names)


def contributors(item):
    """dcterms:contributor - LCNAF headings, roles removed, for facets."""
    names = [strip_relator(n) for n in as_list(item.get("contributor_names"))]
    if not names:
        names = [strip_relator(c["title"])
                 for c in as_list(item.get("creators"))
                 if isinstance(c, dict) and c.get("title")]
    return join(names)


def raw_date_statement(item):
    """The MARC 260 $c date as found in the source, brackets and all."""
    statement = first(item.get("created_published_date"))
    if statement:
        return str(statement).strip()
    published = first(item.get("created_published"))
    if not published:
        return ""
    # "Place : Publisher, $c" -> the date follows the last comma
    return str(published).rsplit(", ", 1)[-1].strip()


def date_of_creation(item):
    """dcterms:temporal - MARC 260 $c, as a readable string."""
    return strip_end_period(strip_brackets(raw_date_statement(item)))


def precise_date(statement, year):
    """Find a full or year-month date in a 260 $c statement.

    Returns "" for ranges and approximate dates, or when the statement
    is about a different year than `year`.
    """
    text = strip_brackets(statement).lower()
    if not text or re.search(r"between|ca\.|circa|\?", text):
        return ""
    iso = re.search(r"\b(\d{4})-(\d{2})-(\d{2})\b", text)
    if iso:
        return iso.group(0) if iso.group(1) == year else ""
    if set(re.findall(r"\b\d{4}\b", text)) != {year}:
        return ""
    for word in re.findall(r"[a-z]+", text):
        if word in MONTH_WORDS:
            month = MONTH_WORDS[word]
            day = re.search(word + r"\.? (\d{1,2})\b", text)
            if day and 1 <= int(day.group(1)) <= 31:
                return "{}-{:02d}-{:02d}".format(
                    year, month, int(day.group(1)))
            return "{}-{:02d}".format(year, month)
    return ""


def sort_date(item):
    """dcterms:date - ISO 8601, year only when month/day are unknown.

    LOC fills unknown months and days with "-01-01", so a YYYY-01-01 date
    is treated as a year. When the 260 $c statement gives a more precise
    date in that same year (e.g. "2011 March 8."), that date is used.
    """
    value = str(first(item.get("date")) or "").strip()
    match = re.fullmatch(r"(\d{4})(?:-?(\d{2}))?(?:-?(\d{2}))?", value)
    if not match:
        return ""
    year, month, day = match.groups()
    if month and day and (month, day) != ("01", "01"):
        return "{}-{}-{}".format(year, month, day)
    if month and not day and month != "01":
        return "{}-{}".format(year, month)
    return precise_date(raw_date_statement(item), year) or year


def location(item):
    """dcterms:spatial - "Street, City, County, State, Country"."""
    parts = []
    for key in ("location_city", "location_county", "location_state",
                "location_country"):
        parts.extend(capitalize_words(v) for v in as_list(item.get(key)))
    places = [", ".join(dedupe(parts))] if parts else []

    if not places:
        # Fall back on the LCSH place headings: "Colorado--Pueblo"
        for place in as_list(item.get("place")):
            if isinstance(place, dict) and place.get("title"):
                levels = squash(place["title"]).split("--")
                places.append(", ".join(reversed(levels)))

    coordinates = as_list(item.get("latlong"))
    if not coordinates:
        for place in as_list(item.get("place")):
            if isinstance(place, dict) and place.get("latitude"):
                coordinates = [place["latitude"], place.get("longitude")]
                break
    if places and coordinates and len(as_list(coordinates)) == 2:
        lat, lon = as_list(coordinates)
        places[0] = "{} ({}, {})".format(places[0], lat, lon)
    return join(places)


def split_medium(item):
    """Split a MARC 300 statement into (medium, extent) at " ; "."""
    statement = squash(first(item.get("medium")) or "")
    medium, _, extent = statement.partition(" ; ")
    return strip_end_period(medium), strip_end_period(extent)


def medium(item):
    """dcterms:medium - "1 transparency : color"."""
    return split_medium(item)[0]


def extent(item):
    """dcterms:extent - "4 x 5 in. or smaller"."""
    return split_medium(item)[1]


def description(item):
    """dcterms:abstract - what the image shows.

    LOC descriptions often repeat the physical description before " | ";
    that part is already in Medium/Extent, so it is dropped here.
    """
    physical = squash(first(item.get("medium")) or "").rstrip(".").lower()
    keep = []
    for text in as_list(item.get("description")):
        for segment in str(text).split(" | "):
            segment = squash(segment)
            if segment and segment.rstrip(".").lower() != physical:
                keep.append(segment)
    return " ".join(keep)


def languages(item):
    """dcterms:language"""
    return join(capitalize_words(v) for v in as_list(item.get("language")))


def publication(item):
    """dcterms:publisher - MARC 260 $a : $b, without the $c date."""
    published = squash(first(item.get("created_published")) or "")
    if ":" not in published:
        return ""
    date = raw_date_statement(item)
    position = published.rfind(date) if date else -1
    if position > 0:
        published = published[:position]
    return strip_brackets(published).rstrip(" ,;:")


def subjects(item):
    """dcterms:subject - LCSH headings plus any place headings missing."""
    headings = [squash(h) for h in as_list(item.get("subject_headings"))]
    for place in as_list(item.get("place")):
        if isinstance(place, dict) and place.get("title"):
            heading = squash(place["title"])
            if not any(heading in h for h in headings):
                headings.append(heading)
    return join(headings)


def genres(item):
    """dcterms:format - LCGFT/TGM genre headings."""
    return join(squash(g) for g in as_list(item.get("genre")))


def notes(item):
    """dcterms:description"""
    return join(squash(n) for n in as_list(item.get("notes")))


def alternate_titles(item):
    """dcterms:alternative"""
    titles = as_list(item.get("translated_title"))
    titles += as_list(item.get("other_title"))
    return join(squash(t) for t in titles)


def belongs_to(item):
    """dcterms:isPartOf - the source collection(s).

    source_collection repeats the collector's name heading in front of
    the collection title ("Margolies, John John Margolies ..."), so that
    heading is removed. Without a source_collection, the named collections
    in collections, part_of_group and partof are used.
    """
    names = [strip_relator(n) for n in as_list(item.get("contributor_names"))]
    found = []
    for text in as_list(item.get("source_collection")):
        text = squash(text)
        for name in names:
            if text.startswith(name + " ") or text.startswith(name + "."):
                text = text[len(name):].lstrip(". ")
                break
        found.append(strip_end_period(text))
    if found:
        return join(found)

    for collection in as_list(item.get("collections")):
        if isinstance(collection, dict) and collection.get("title"):
            found.append(squash(collection["title"]))
    found.extend(squash(g) for g in as_list(item.get("part_of_group")))
    for part in as_list(item.get("partof")):
        if isinstance(part, dict) and "/collections/" in part.get("url", ""):
            found.append(capitalize_words(part["title"]))
    return join(found)


def link(item):
    """dcterms:identifier - permalink to the LC Online Catalog record."""
    for key in ("url", "link"):
        url = first(item.get(key))
        if url:
            return https(url)
    return ""


def source(item):
    """dcterms:source - the holding repository and its division."""
    divisions = []
    titles = [str(p.get("title", "")).lower()
              for p in as_list(item.get("partof")) if isinstance(p, dict)]
    for text in titles:
        if text.endswith("division"):
            text = text.replace("prints and photographs",
                                "prints & photographs")
            divisions.append("Library of Congress " + capitalize_words(text))
    if not divisions and any("prints & photographs" in t for t in titles):
        divisions.append("Library of Congress Prints & Photographs Division")
    if not divisions:
        divisions.append("Library of Congress")
    return join(divisions)


def digital_identifiers(item):
    """dcterms:hasFormat - reproduction numbers, or handles if none."""
    ids = [i for i, _ in parse_repro_numbers(
        item.get("reproduction_number"))]
    if not ids:
        for handle in as_list(item.get("digital_id")):
            match = re.search(r"(?:https?:)?//hdl\.loc\.gov/\S+",
                              str(handle))
            if match:
                ids.append(https(match.group(0)).replace("http:", "https:"))
    return join(ids)


def date_of_digital_creation(item):
    """dcterms:created - ISO 8601 date of the digital record."""
    match = re.match(r"\d{4}-\d{2}-\d{2}", str(item.get("created", "")))
    return match.group(0) if match else ""


def resource_types(item):
    """dcterms:type - "digital file from original print, files: 1"."""
    captions = [c for _, c in parse_repro_numbers(
        item.get("reproduction_number"))]
    types = []
    for i, resource in enumerate(as_list(item.get("resources"))):
        if not isinstance(resource, dict):
            continue
        caption = resource.get("caption")
        if not caption and i < len(captions):
            caption = captions[i]
        files = resource.get("files")
        parts = [squash(caption)] if caption else []
        if files is not None:
            parts.append("files: {}".format(files))
        types.append(", ".join(parts))
    if not types:
        types = captions
    return join(types)


def images(item):
    """schema:contentUrl - image file URLs in every available size."""
    return join(https(u) for u in as_list(item.get("image_url")))


TRANSFORMS = {
    "dcterms:isFormatOf": source_item,
    "dcterms:title": title,
    "dcterms:creator": creators,
    "dcterms:date": sort_date,
    "dcterms:temporal": date_of_creation,
    "dcterms:spatial": location,
    "dcterms:medium": medium,
    "dcterms:extent": extent,
    "dcterms:abstract": description,
    "dcterms:language": languages,
    "dcterms:publisher": publication,
    "dcterms:contributor": contributors,
    "dcterms:subject": subjects,
    "dcterms:format": genres,
    "dcterms:description": notes,
    "dcterms:alternative": alternate_titles,
    "dcterms:isPartOf": belongs_to,
    "dcterms:identifier": link,
    "dcterms:source": source,
    "dcterms:hasFormat": digital_identifiers,
    "dcterms:created": date_of_digital_creation,
    "dcterms:type": resource_types,
    "schema:contentUrl": images,
}


# ---------------------------------------------------------------------------
# Transform, check and write
# ---------------------------------------------------------------------------

def transform_item(item):
    """Apply the MAP to one item and return an ordered row."""
    return OrderedDict(
        (term, TRANSFORMS[term](item)) for _, term, _ in MAP_FIELDS)


def missing_required(row):
    """Return the labels of required MAP elements left empty."""
    return [label for label, term, required in MAP_FIELDS
            if required and not row[term]]


def write_csv(rows, out_path):
    """Write the transformed rows, one column per MAP element."""
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=[t for _, t, _ in MAP_FIELDS])
        # Header row uses the MAP's element labels, e.g. "Title"
        writer.writerow({t: label for label, t, _ in MAP_FIELDS})
        writer.writerows(rows)


def collect_items(source_path):
    """Read every item from a directory of JSON files or one TSV/CSV."""
    source_path = Path(source_path)
    if not source_path.exists():
        raise FileNotFoundError(
            "No file or folder at {}".format(source_path.resolve()))
    if source_path.is_dir():
        items = []
        for file in sorted(source_path.iterdir()):
            if file.suffix == ".json":
                items.extend(get_item_data(file, "json"))
        return items
    file_type = source_path.suffix.lstrip(".").lower()
    return get_item_data(source_path, file_type)


def main():
    DATA = Path('..', 'Assignment_03--11_13_2026', 'collection_data')
    OUT = Path('.', 'output')

    metadataDir_filepath = DATA / Path('item_metadata')

    parser = argparse.ArgumentParser(
        description="Transform LOC item metadata according to the MAP.")
    parser.add_argument(
        "source", nargs="?", default=metadataDir_filepath,
        help="directory of item JSON files, or a long-format TSV/CSV "
             "(default: %(default)s)")
    parser.add_argument(
        "-o", "--output", default=OUT / "transformed_metadata.csv",
        help="CSV file to write (default: %(default)s)")
    args = parser.parse_args()

    items = collect_items(args.source)
    rows = []
    for item in items:
        row = transform_item(item)
        rows.append(row)
        gaps = missing_required(row)
        if gaps:
            print("{}: missing required {}".format(
                item["_source_file"], ", ".join(gaps)))

    write_csv(rows, args.output)
    print("Wrote {} items to {}".format(len(rows), args.output))


if __name__ == "__main__":
    main()
