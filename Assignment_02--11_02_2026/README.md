# READ ME

## Assignment 2: Metadata Application Profile 

# **Reflection**

    My digital collection is derived from the [Library of Congress Free to Use and Reuse](https://www.loc.gov/free-to-use/) sets, specifically the [Colors Tell the Story](https://www.loc.gov/free-to-use/colors-tell-the-story/) collection of 45 images. This MAP was intended to reflect the primary goal of my digital representation of this collection: to represent both the original document or resource, and the digital surrogate for that object. Due to the Library of Congress’s (LOC) practice of dual-indexding of objects that are part of both the main LC Online Catalog and the LC Prints & Photographs Online Catalog, there are often overlapping attributes containing duplicate metadata, though sometimes formatted differently. Many of the source records are MARC records; only one record had not been individually cataloged. This meant the encoded metadata for each item roughly follows MARC standards and thus making Dublin Core (DCMI) easy to apply following LOC practice.   
    
    In the extracted metadata, there are 112 attribute fields, though most items contain around 75 fields of data; only seven of the original 112 extracted metadata fields are represented in every item. Almost all of the fields are mapped to DCMI, however the Image field providing the extracted URIs for the images was mapped to the [schema.org](http://schema.org) element contentURL. This choice was made in an effort to separate the numerous IDs and URIs, as well as for the ease of HTML encoding of the value. I was also thinking a lot about discoverability while exploiting this metadata, so I added two more rows to the table for whether or not they will be “front-end” or presented to the user within the item record, or used for discovery and sorting on the “back-end.”

*Note: A few of the tables may have extra notes below them about particular decisions made throughout the process.*

# **Element Tables**

| Element Label in My Collection | Source Item |
| :---- | ----- |
| Mapping for My New Collection | dcterms:isFormatOf |
| Description | The unique identifier for the original record of the source item, extracted from the LOC metadata fields containing the Library of Congress Control Number (LCCN). |
| Required? | Yes |
| Repeatable? | No |
| Entry Rules | Use LCCN \| If no LCCN, use Prints\&Photos digital ID |
| Data Type | literal (int, LCCN) |
| Example Entry | 2015632731 |
| Source (LOC) Attribute Name | lccn, library\_of\_congress\_control\_number, number\_lccn |
| DC Mapping | dcterms:isFormatOf |
| Visible on Site? | TRUE |
| Sort/Facet? | FALSE |

| Element Label in My Collection | Title |
| :---- | ----- |
| Mapping for My New Collection | dcterms:title |
| Description | Item title as extracted from original LOC metadata, formatted variously according to origin record. |
| Required? | Yes |
| Repeatable? | No |
| Entry Rules |  |
| Data Type | literal (plain string) |
| Example Entry | Hacienda Horse and Rider, historic neon sign, Las Vegas, Nevada |
| Source (LOC) Attribute Name | title |
| DC Mapping | dcterms:title |
| Visible on Site? | TRUE |
| Sort/Facet? | TRUE |

| Element Label in My Collection | Creator |
| :---- | :---- |
| Mapping for My New Collection | dcterms:creator |
| Description | The primary creator of the described resource, as extracted from original LOC metadata. |
| Required? | Yes |
| Repeatable? | Yes |
| Entry Rules | Use Library of Congress Name Authority Files (LCNAF) OR Model after MARC21 field 100$a$d\$e standards |
| Data Type | literal (formatted string) |
| Example Entry | Reiss, Winold, 1886-1953, designer |
| Source (LOC) Attribute Name | contributors, contributor\_names, creators |
| DC Mapping | dcterms:creator |
| Visible on Site? | TRUE |
| Sort/Facet? | FALSE--see contributors |

| Element Label in My Collection | Sort Date |
| :---- | ----- |
| Mapping for My New Collection | dcterms:date |
| Description | The date of creation for the original resource formatted as an ISO-8601 date for sorting and representation purposes. |
| Required? | Yes |
| Repeatable? | No |
| Entry Rules | Follow ISO-8601 standards \| When no day/month present use year only |
| Data Type | literal (formatted string) |
| Example Entry | 2015-05-23 |
| Source (LOC) Attribute Name | date |
| DC Mapping | dcterms:date |
| Visible on Site? | FALSE |
| Sort/Facet? | TRUE |

Note: The Sort Date and Date of Creation fields were selected from 6? extracted LOC fields that contained data representing dates. Some of these dates reflected MARC cataloging practices, a feature of the metadata I wanted to use for presenting my timestamp-related data for overall readability. It was however, important to allow for the ability to functionally browse by date which was also represented in the original data.

| Element Label in My Collection | Date of Creation |
| :---- | ----- |
| Mapping for My New Collection | dcterms:temporal |
| Description | The date of original creation, a string represented as a MARC21 260\$c field represented in the original extracted LOC metadata. |
| Required? | No, Recommended |
| Repeatable? | No |
| Entry Rules | Model after MARC21 field 260\$c standards |
| Data Type | literal (formatted string) |
| Example Entry | between ca. 1890 and ca. 1900 |
| Source (LOC) Attribute Name | created\_published\_date |
| DC Mapping | dcterms:temporal |
| Visible on Site? | TRUE |
| Sort/Facet? | FALSE |

Note: This also helps represent approximate dates or date ranges with more complexity, such as estimated start or end dates.

| Element Label in My Collection | Location |
| :---- | :---- |
| Mapping for My New Collection | dcterms:spatial |
| Description | A combination of location-based data fields represented as one descriptive string. |
| Required? | No, Recommended |
| Repeatable? | Yes |
| Entry Rules | \<Street, City, County, State, Country\> |
| Data Type | literal (formatted string) |
| Example Entry | Pueblo, Colorado, United States |
| Source (LOC) Attribute Name | location, location\_city, location\_county, location\_state, location\_country, latlong, lonlat |
| DC Mapping | dcterms:spatial |
| Visible on Site? | FALSE--see subject |
| Sort/Facet? | FALSE--see subject |

| Element Label in My Collection | Medium |
| :---- | ----- |
| Mapping for My New Collection | dcterms:medium |
| Description | The physical medium of the original resource extracted from the LOC metadata. |
| Required? | Yes |
| Repeatable? | No |
| Entry Rules |  |
| Data Type | literal (formatted string) |
| Example Entry | 1 transparency : color |
| Source (LOC) Attribute Name | medium |
| DC Mapping | dcterms:medium |
| Visible on Site? | TRUE |
| Sort/Facet? | FALSE |

| Element Label in My Collection | Extent |
| :---- | ----- |
| Mapping for My New Collection | dcterms:extent |
| Description | The physical extent of the original resource extracted from the LOC metadata. |
| Required? | No, Recommended |
| Repeatable? | No |
| Entry Rules |  |
| Data Type | literal (formatted string) |
| Example Entry | 4 x 5 in. or smaller |
| Source (LOC) Attribute Name | medium |
| DC Mapping | dcterms:extent |
| Visible on Site? | TRUE |
| Sort/Facet? | FALSE |

| Element Label in My Collection | Description |
| :---- | ----- |
| Mapping for My New Collection | dcterms:abstract |
| Description | Short line of description of the image/what is visually represented in the item as extracted from original LOC metadata. |
| Required? | No, Recommended |
| Repeatable? | No |
| Entry Rules |  |
| Data Type | literal (plain string) |
| Example Entry | Poster showing Uncle Sam and a farmer with ears of corn. |
| Source (LOC) Attribute Name | description |
| DC Mapping | dcterms:abstract |
| Visible on Site? | TRUE |
| Sort/Facet? | FALSE |

| Element Label in My Collection | Language |
| :---- | ----- |
| Mapping for My New Collection | dcterms:language |
| Description | The language(s) the item is represented in as extracted from original LOC metadata. |
| Required? | Yes |
| Repeatable? | Yes |
| Entry Rules |  |
| Data Type | literal (plain string) |
| Example Entry | English \| German |
| Source (LOC) Attribute Name | language |
| DC Mapping | dcterms:language |
| Visible on Site? | TRUE |
| Sort/Facet? | TRUE |

| Element Label in My Collection | Publication |
| :---- | ----- |
| Mapping for My New Collection | dcterms:publisher |
| Description | The imprint of the item where applicable, a string extracted from a MARC21 260 (excepting \$c) field represented in the original extracted LOC metadata. |
| Required? | No, Optional |
| Repeatable? | No |
| Entry Rules | Model after MARC21 field 260 standards |
| Data Type | literal (formatted string) |
| Example Entry | Philadelphia : Virchaux & Co. |
| Source (LOC) Attribute Name | created\_published |
| DC Mapping | dcterms:publisher |
| Visible on Site? | TRUE |
| Sort/Facet? | FALSE |

| Element Label in My Collection | Contributors |
| :---- | ----- |
| Mapping for My New Collection | dcterms:contributor |
| Description | The contributors to the described resource, as extracted from original LOC metadata, formatted as LCNAFs. |
| Required? | No, Recommended (as needed) |
| Repeatable? | Yes |
| Entry Rules | Use LCNAFs |
| Data Type | fixed (formatted string) |
| Example Entry | Greater Yellowstone Post-fire Resource Assessment Committee (U.S.). Burned Area Survey Team \| Geometronics Service Center (U.S.) |
| Source (LOC) Attribute Name | contributors |
| DC Mapping | dcterms:contributor |
| Visible on Site? | TRUE |
| Sort/Facet? | TRUE |

| Element Label in My Collection | Subjects |
| :---- | ----- |
| Mapping for My New Collection | dcterms:subject |
| Description | The Library of Congres subject headings (LCSH) for both subject (and location) authorities as extracted from original LOC metadata. |
| Required? | No, Recommended |
| Repeatable? | Yes |
| Entry Rules | Use LCSH Authorities |
| Data Type | fixed (formatted string) |
| Example Entry | Miniature golf--1980-1990' \| 'United States--Pennsylvania--Wyoming' |
| Source (LOC) Attribute Name | subject\_headings, place |
| DC Mapping | dcterms:subject |
| Visible on Site? | TRUE |
| Sort/Facet? | TRUE |

 

| Element Label in My Collection | Genres |
| :---- | ----- |
| Mapping for My New Collection | dcterms:format |
| Description | The Library of Congres genre/form headings (LCGFT) for genre authorities as extracted from original LOC metadata. |
| Required? | No, Recommended |
| Repeatable? | Yes |
| Entry Rules |  |
| Data Type | fixed (string following LCGFT standards) |
| Example Entry | Prints--Color--1930-1940. \| Travel posters--1930-1940. |
| Source (LOC) Attribute Name | genre |
| DC Mapping | dcterms:format |
| Visible on Site? | TRUE |
| Sort/Facet? | TRUE |

| Element Label in My Collection | Notes |
| :---- | ----- |
| Mapping for My New Collection | dcterms:description |
| Description | Notes appended to the original item record/LOC metadata that may contain additional descriptive information. |
| Required? | No, Optional |
| Repeatable? | Yes |
| Entry Rules |  |
| Data Type | literal (plain string) |
| Example Entry | No. 759\. Title page of "Paper Hanging 55." Deposited 5th August 1815 by Virchaux & Co. as proprietors' penned on back. \| Title from item. |
| Source (LOC) Attribute Name | notes |
| DC Mapping | dcterms:description |
| Visible on Site? | TRUE |
| Sort/Facet? | FALSE |

| Element Label in My Collection | Alternate Title |
| :---- | ----- |
| Mapping for My New Collection | dcterms:alternative |
| Description | Alternative titles provided for the items, either translatins or other versions as exctracted from original LOC metadata. |
| Required? | No, Optional (as needed) |
| Repeatable? | Yes |
| Entry Rules |  |
| Data Type | literal (plain string) |
| Example Entry | Peasant girls. \[Russian Empire\] |
| Source (LOC) Attribute Name | translated\_title, other\_title |
| DC Mapping | dcterms:alternative |
| Visible on Site? | TRUE |
| Sort/Facet? | FALSE |

| Element Label in My Collection | Belongs To |
| :---- | ----- |
| Mapping for My New Collection | dcterms:isPartOf |
| Description | The source collection(s) the original item belongs to as extracted from LOC metadata. |
| Required? | No, Recommended (as needed) |
| Repeatable? | Yes |
| Entry Rules |  |
| Data Type | literal (plain string) |
| Example Entry | John Margolies Roadside America photograph archive |
| Source (LOC) Attribute Name | source\_collection (also: collections, part\_of\_group, partof) |
| DC Mapping | dcterms:isPartOf |
| Visible on Site? | TRUE |
| Sort/Facet? | TRUE |

| Element Label in My Collection | Link |
| :---- | ----- |
| Mapping for My New Collection | dcterms:identifier |
| Description | The Universal Resource Identifier (URI) of the original item record in the LC Online Catalog. |
| Required? | Yes |
| Repeatable? | No |
| Entry Rules | Must be a permalink |
| Data Type | literal (string, URL) |
| Example Entry | [http\://www\.loc.gov/item/2008675952/](http://www.loc.gov/item/2008675952/) |
| Source (LOC) Attribute Name | url, link |
| DC Mapping | dcterms:identifier |
| Visible on Site? | TRUE |
| Sort/Facet? | FALSE |

| Element Label in My Collection | Source |
| :---- | ----- |
| Mapping for My New Collection | dcterms:source |
| Description | The source repository that holds the original item as extracted from LOC metadata. |
| Required? | Yes |
| Repeatable? | Yes |
| Entry Rules | If present, the division of the source repository can also be stored under this field. |
| Data Type | literal (plain string) |
| Example Entry | Library of Congress Prints & Photographs Division |
| Source (LOC) Attribute Name | collections, part\_of\_group, partof |
| DC Mapping | dcterms:source |
| Visible on Site? | TRUE |
| Sort/Facet? | TRUE |

| Element Label in My Collection | Digital Identifier |
| :---- | ----- |
| Mapping for My New Collection | dcterms:hasFormat |
| Description | The unique identifier for the record of the digital item, extracted from the LOC metadata fields containing the digital identifiers and reproduction numbers. |
| Required? | Yes |
| Repeatable? | Yes |
| Entry Rules |  |
| Data Type | literal (plain string) |
| Example Entry | LC-DIG-ppmsca-16652 |
| Source (LOC) Attribute Name | digital\_id, reproduction\_number |
| DC Mapping | dcterms:hasFormat |
| Visible on Site? | TRUE |
| Sort/Facet? | FALSE |

| Element Label in My Collection | Date of Digital Creation |
| :---- | ----- |
| Mapping for My New Collection | dcterms:created |
| Description | The date of creation of the record for the digitized version/digital surrogate of the object, as extracted from original LOC metadata. |
| Required? | No, Recommended |
| Repeatable? | No |
| Entry Rules | Follow ISO-8601 standards |
| Data Type | literal (formatted string) |
| Example Entry | 2019-09-17 |
| Source (LOC) Attribute Name | created |
| DC Mapping | dcterms:created |
| Visible on Site? | some kind of image/metadata tab |
| Sort/Facet? | FALSE |

| Element Label in My Collection | Resource Type |
| :---- | ----- |
| Mapping for My New Collection | dcterms:type |
| Description | The electronic resource type of the digital item as extracted from LOC metadata. |
| Required? | No, Recommended |
| Repeatable? | Yes |
| Entry Rules |  |
| Data Type | literal (plain string) |
| Example Entry | digital file from original print, files: 1 |
| Source (LOC) Attribute Name | resources, reproduction\_number |
| DC Mapping | dcterms:type |
| Visible on Site? | TRUE |
| Sort/Facet? | TRUE(?) |

| Element Label in My Collection | Image |
| :---- | ----- |
| Mapping for My New Collection | contentURL (schema.org) |
| Description | The links to the image files of the resource in various sizes as extracted from the LOC metadata. |
| Required? | Yes |
| Repeatable? | Yes |
| Entry Rules | Must be a permalink |
| Data Type | literal (string, URL) |
| Example Entry | [https\://tile.loc.gov/storage-services/service/pnp/mrg/03200/03293\_150px.jpg\#h=150\&w=104](https://tile.loc.gov/storage-services/service/pnp/mrg/03200/03293_150px.jpg#h=150&w=104) \| [https\://tile.loc.gov/storage-services/service/pnp/mrg/03200/03293r.jpg\#h=640\&w=446](https://tile.loc.gov/storage-services/service/pnp/mrg/03200/03293r.jpg#h=640&w=446) \| [https\://tile.loc.gov/storage-services/service/pnp/mrg/03200/03293v.jpg\#h=1024\&w=713](https://tile.loc.gov/storage-services/service/pnp/mrg/03200/03293v.jpg#h=1024&w=713) |
| Source (LOC) Attribute Name | image\_url |
| DC Mapping | N/A: https\://schema.org/contentUrl |
| Visible on Site? | TRUE(?) |
| Sort/Facet? | FALSE |

