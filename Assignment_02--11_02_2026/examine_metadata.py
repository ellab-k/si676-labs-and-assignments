import json
from pathlib import Path

def load_metadata(file):
    """
    Opens a specfied JSON metadata file from provided path/filename.

    Parameters
    ----------
        file (str / Posix Path object): The path to the metadata file. Must be JSON format.

    Returns
    -------
        dict : The loaded metadata as a Python dictionary object.
    """
    with open(file, "r") as f:
        return json.loads(f.read())


def main():


    metadata_fields_file = Path('.','metadata_fields.tsv')
    metadata_dir = Path("/Users/ebk/Documents/UMSI/F2026/SI-676/Labs_and_Assignments/si676-labs-and-assignments/Assignment_03--11_13_2026/collection_data/item_metadata")


    with open(metadata_fields_file, 'w') as f:
        f.write('itm\tlvl\tidx\tattribute\tvalue\n')
        itm=lvl=idx=1
        for file in metadata_dir.iterdir():
            metadata = load_metadata(file)
            for key, value in metadata.items():
                value = str(value).replace('\n', '')
                f.writelines(str(itm) + '\t' + str(lvl) + '\t' + str(idx) + '\t' + str(key) + '\t' + str(value) + '\n')
                idx+=1
                lvl+=1
            lvl=1
            itm+=1

if __name__ == "__main__":
    main()