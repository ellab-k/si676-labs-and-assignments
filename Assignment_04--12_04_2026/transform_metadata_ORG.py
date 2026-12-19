import csv
import json

# for working with local files
from pathlib import Path

"""
OVERVIEW:
---------
At a high level, the transformation step involves the creation of code or another implementation workflow, 
which will search the item metadata files downloaded previously, extract the target fields identified in the MAP, 
then write that information to a CSV for ingest or loading into a new presentation platform.
"""

ALLOWED_KEYS = [
    "collections", "contributor_names", "contributors", "created", "created_published", 
    "created_published_date", "creators", "date", "description", "digital_id", "genre", 
    "image_url", "language", "latlong", "lccn", "library_of_congress_control_number", 
    "link", "location", "location_city", "location_country", "location_county", "location_state", "lonlat", 
    "medium", "notes", "number_lccn", "other_title", "part_of_group", "partof", "place", "reproduction_number", 
    "resources", "source_collection", "subject_headings", "title", "url", "translated_title"]

def get_item_data(filepath, file_type="json"):
    """
    *Accepts JSONs or CSVs
    """
    if file_type == "json":
        with open(filepath, "r") as f:
            data = json.load(f)
        dict = {}
        for key in data:
            if key in ALLOWED_KEYS:
                dict.update({key: data[key]})
    return dict


def main():

    DATA = Path('..', 'si676-labs-and-assignments', 'Assignment_03--11_13_2026', 'collection_data')
    OUT = Path('.', 'output')

    metadataDir_filepath = DATA / Path('item_metadata')

    metadata_file_list = []
    for file in metadataDir_filepath.iterdir():
        if file.suffix == ".json":
            metadata_file_list.append(file)

    get_item_data(metadata_file_list[15])

if __name__ == "__main__":
    main()
