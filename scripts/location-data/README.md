# Climora Location Data Verification

## 1. Purpose

This directory contains scripts, dependency definitions, validation reports, and documentation for verifying Nigerian administrative locations and populated-place data for Climora.

The verification work covers:

- GeoNames ADM1 and ADM2 administrative records.
- Comparison of GeoNames ADM2 records against official LGA boundary polygons.
- Candidate duplicate identification and manual-review preparation.
- Coordinate and administrative-boundary validation.
- Canonical-name recommendations without modifying original source records.
- Populated-place inventory and OD-04 location-search assessment.

All validation scripts should be run from the repository root.

---

## 2. Directory Structure

```text
scripts/
  location-data/
    README.md
    requirements.txt
    validate_locations_v2.py
    verify_candidate_boundaries.py
    verify_candidate_coordinates.py
    investigate_outside_coordinates.py
    final_candidate_assessment.py
    validate_all_boundaries.py
    audit_adm1_00_assignments.py
    summarize_od04_inventory.py
    validation-reports/
    validation-reports-v2/

research/
  location-data/
    NG.txt
    NG.zip
    NG/
      readme.txt
    official-boundaries/
    nga_admin_boundaries.shp.zip
```

### Directory responsibilities

| Directory | Responsibility |
|---|---|
| `scripts/location-data/` | Verification scripts, dependencies, and documentation |
| `scripts/location-data/validation-reports/` | Earlier validation outputs |
| `scripts/location-data/validation-reports-v2/` | Updated validation and review outputs |
| `research/location-data/` | Source datasets and supporting research material |
| `research/location-data/official-boundaries/` | Extracted administrative boundary shapefiles |

Generated reports should be preserved because later review and reconciliation work depends on them.

---

## 3. Data Sources and Licensing

### 3.1 GeoNames Nigeria Gazetteer

Source: https://www.geonames.org/

The Nigeria GeoNames extract is stored under:

- `research/location-data/NG.zip`
- `research/location-data/NG.txt`
- `research/location-data/NG/readme.txt`

The GeoNames readme identifies the Gazetteer data licence as:

**Creative Commons Attribution 4.0 International (CC BY 4.0).**

GeoNames provides the data without warranty of accuracy, timeliness, or completeness.

The source is tab-delimited UTF-8 and contains 19 fields, including:

- GeoNames identifier.
- Name and ASCII name.
- Alternate names.
- Latitude and longitude.
- Feature class and feature code.
- Country and administrative codes.
- Population.
- Timezone.
- Modification date.

Relevant classifications:

| Classification | Meaning |
|---|---|
| `feature_class=P` | Populated places, including cities and villages |
| `feature_class=A` | Administrative features |
| `admin1_code=00` | General features for which GeoNames does not define a specific ADM1 code |

GeoNames alternate names may contain historical, colloquial, and other name variants. They should not automatically be treated as approved canonical names.

Attribution and licence information should be retained when the data is used or redistributed.

### 3.2 Nigerian Administrative Boundary Dataset

The local boundary archive is:

`research/location-data/nga_admin_boundaries.shp.zip`

The extracted ADM2 shapefile is:

`research/location-data/official-boundaries/nga_admin2.shp`

The local dataset contains:

- 774 ADM2/LGA polygons.
- 37 ADM1/state areas.
- WGS84 coordinate reference system (EPSG:4326).
- Dataset version 1.
- Metadata update date: 2026-12-18.
- Valid-from date: 2019-04-17.

The archive appears consistent with the Nigeria Subnational Administrative Boundaries (COD-AB) dataset.

However, the exact provenance and licence of the local archive have not yet been independently verified against the original published resource.

**Redistribution note:** Confirm the exact source attribution and applicable licence for this boundary archive before redistributing it or incorporating it into a public release.

---

## 4. Requirements and Installation

The verification environment uses Python 3.14.

Dependencies are pinned in `requirements.txt`:

```text
pandas==3.1.2
geopandas==1.2.1
shapely==2.2.0
pyproj==3.8.0
```

Install dependencies from the repository root:

```powershell
python -m pip install -r .\scripts\location-data\requirements.txt
```

### Dependency responsibilities

| Package | Purpose |
|---|---|
| pandas | Tabular data loading, transformation, and reporting |
| geopandas | Geospatial data processing and spatial operations |
| shapely | Geometry operations and spatial comparisons |
| pyproj | Coordinate reference systems and geodesic calculations |

---

## 5. Execution Order

Run the scripts from the repository root.

### Step 1: Initial location validation

```powershell
python .\scripts\location-data\validate_locations_v2.py
```

Performs the initial administrative location validation and produces supporting reports.

### Step 2: Candidate boundary verification

```powershell
python .\scripts\location-data\verify_candidate_boundaries.py
```

Compares candidate administrative records against official boundary names.

### Step 3: Candidate coordinate verification

```powershell
python .\scripts\location-data\verify_candidate_coordinates.py
```

Investigates coordinate consistency for candidate administrative records.

### Step 4: Outside-coordinate investigation

```powershell
python .\scripts\location-data\investigate_outside_coordinates.py
```

Investigates records whose coordinates do not fall within their expected named administrative boundaries.

### Step 5: Final candidate assessment

```powershell
python .\scripts\location-data\final_candidate_assessment.py
```

Consolidates candidate evidence and assigns review classifications.

### Step 6: Full ADM2 boundary validation

```powershell
python .\scripts\location-data\validate_all_boundaries.py
```

Validates all 785 GeoNames ADM2 records against the official LGA polygons.

### Step 7: ADM1 code `00` assignment audit

```powershell
python .\scripts\location-data\audit_adm1_00_assignments.py
```

Reviews populated-place records without a specific GeoNames ADM1 code and evaluates provisional spatial assignments.

### Step 8: OD-04 populated-place inventory

```powershell
python .\scripts\location-data\summarize_od04_inventory.py
```

Summarizes populated-place coverage and administrative hierarchy completeness.

**Important:** Some scripts use reports generated by earlier stages. Run the workflow in sequence and preserve intermediate outputs.

---

## 6. Validation Findings

### 6.1 Source Inventory

The GeoNames Nigeria extract contains 76,333 records.

The populated-place inventory identified 61,429 records classified under feature class `P`.

| Measure | Result |
|---|---:|
| Total GeoNames Nigeria records | 76,333 |
| GeoNames populated-place records (`P`) | 61,429 |
| Unique populated-place IDs | 61,429 |
| GeoNames ADM2 records | 785 |
| Official ADM2/LGA polygons | 774 |
| GeoNames ADM1 areas | 37 |
| Official ADM1/state areas | 37 |

All 61,429 populated-place records have unique identifiers.

The inventory found:

- No missing populated-place coordinates.
- No invalid populated-place coordinates.
- 10,556 populated-place records without an ADM2 code.
- 309 populated-place records with `admin1_code=00`.

### 6.2 ADM2 Reconciliation

The 785 GeoNames ADM2 records were compared against 774 official LGA boundary polygons.

The state-level comparison accounts for 11 excess GeoNames records:

| State | Excess records |
|---|---:|
| Lagos | 2 |
| Benue | 2 |
| Imo | 1 |
| Kebbi | 2 |
| Yobe | 1 |
| Abia | 2 |
| Rivers | 1 |
| **Total** | **11** |

Eleven candidate records/pairs were identified for reconciliation, including a supplemental Benue Buruku candidate.

These candidates explain the numerical difference between the two datasets, but they are not all confirmed duplicates.

Current candidate assessment:

| Classification | Count |
|---|---:|
| Likely duplicate, corroborated | 8 |
| Likely duplicate with coordinate discrepancy | 2 |
| Unresolved major coordinate discrepancy | 1 |
| **Total candidates** | **11** |

All 11 candidates remain pending final manual review.

No canonical IDs have been automatically confirmed, and no original source records have been modified.

### 6.3 Full ADM2 Boundary Validation

The script `validate_all_boundaries.py` checks all 785 GeoNames ADM2 records against the official boundary polygons.

Validation results:

| Validation measure | Result |
|---|---:|
| Source ADM2 records | 785 |
| Output rows | 785 |
| Unique GeoNames IDs | 785 |
| Exact name matches | 753 |
| Unmatched names | 32 |
| Ambiguous names | 0 |
| Inside named boundary | 737 |
| Outside named boundary | 16 |
| Unmatched names with spatial candidates | 32 |
| Without containing state boundary | 0 |
| Invalid coordinates | 0 |

The 16 records outside their corresponding named boundary require manual review.

Notable discrepancies include:

- Yola North and Yola South in Adamawa.
- Isiala Ngwa North and Isiala Ngwa South in Abia.
- Yauri in Kebbi.
- Other records whose source coordinates fall within a different LGA polygon from the named administrative area.

The 32 unmatched names have spatial candidates within their corresponding state.

However, spatial containment alone does not establish that a GeoNames record and a boundary polygon represent the same administrative entity.

No canonical names were automatically approved, and no original GeoNames records were modified.

### 6.4 Canonical Name Review

The canonical-name review crosswalk contains 32 records.

Current review status:

| Review classification | Count |
|---|---:|
| Provisional recommendations pending approval | 29 |
| Pending identity verification | 2 |
| Unresolved name-coordinate conflict | 1 |
| Approved canonical names | 0 |

The crosswalk contains proposed spellings, review classifications, confidence assessments, and reviewer notes.

Examples of records requiring review include:

- Mbatoli / Mbaitoli.
- Bukuru / Buruku.
- Markurdi / Makurdi.
- Makarfi / Markafi.
- Nasarawa Egon / Nasarawa-Eggon.
- Ifako-Ijaiye / Ifako-Ijaye.

The Kano Nassarawa record remains unresolved because its source name and alternate names support Nassarawa, while its coordinates fall within the Fagge polygon.

The crosswalk is a review aid. It does not overwrite GeoNames source names or establish final administrative naming decisions.

### 6.5 ADM1 Code `00` Review

The populated-place inventory identified 309 records with `admin1_code=00`.

Spatial review found:

| Measure | Result |
|---|---:|
| Records reviewed | 309 |
| Unique GeoNames IDs | 309 |
| Records with a single containing LGA polygon | 305 |
| Records without a containing boundary match | 4 |
| Records with multiple containing-boundary matches | 0 |

The 305 spatially matched records have provisional state/LGA associations based on their coordinates and boundary metadata.

These assignments are not source-confirmed administrative relationships.

The four unmatched records remain pending manual administrative review.

Source administrative codes have not been changed.

### 6.6 Populated-Place Administrative Coverage

Of the 61,429 populated-place records:

- 10,556 have no ADM2 code.
- 309 use ADM1 code `00`.
- 305 of those 309 have provisional spatial assignments.
- 4 remain unmatched for manual review.

This means populated-place coverage is broader than the available administrative hierarchy.

A place record should not be assumed to have a verified state or LGA association merely because its coordinates are present.

---

## 7. OD-04 Recommendation

### Recommended approach

**Use the bundled GeoNames Nigeria populated-place dataset as the primary initial source for Climora's manual location search, with an external geocoding provider kept optional behind an adapter.**

Reasons:

1. The inventory contains 61,429 populated-place records.
2. It includes multiple populated-place feature types, including cities, towns, and villages.
3. It provides coordinates and source identifiers suitable for an initial searchable location catalogue.
4. It avoids making a live third-party geocoding service a mandatory dependency for the first release.

### Coverage limitations

The following limitations must be considered:

- The presence of towns in the dataset does not establish complete town coverage.
- Exhaustive community and village coverage has not been demonstrated.
- 10,556 populated-place records lack ADM2 codes, so LGA hierarchy coverage is incomplete.
- Some administrative records and coordinates still require manual review.
- GeoNames does not warrant the completeness or accuracy of its data.

The first release should therefore avoid promising complete coverage of every town, village, or community in Nigeria.

### External geocoding

An external geocoding provider can be considered later if measured search gaps justify the additional dependency, cost, and integration work.

A future provider should be integrated behind an adapter so that the application can change or supplement its location source without changing the API contract.

A mandatory live third-party geocoding dependency is not recommended for the initial release.

### Proposed API contract

The proposed endpoint remains:

`GET /api/v1/places`

Expected query and response characteristics:

| Field | Requirement |
|---|---|
| Search parameter | `q` |
| Minimum query length | 2 characters |
| Result name | Place name |
| Result region | State or administrative region |
| Latitude | Geographic latitude |
| Longitude | Geographic longitude |
| Timezone | Place timezone |

The underlying data source can change behind the implementation without requiring a change to the API contract.

---

## 8. Data Integrity and Review Rules

The following rules apply to this verification work:

1. Preserve original GeoNames records and source identifiers.
2. Do not automatically approve canonical names based solely on spelling similarity.
3. Do not automatically confirm duplicate records based solely on matching names.
4. Treat spatial containment as supporting evidence, not proof of administrative identity.
5. Keep coordinate discrepancies and unresolved identity cases available for manual review.
6. Keep provisional spatial assignments separate from original source administrative codes.
7. Verify boundary-data provenance and licence before redistribution.
8. Do not claim complete town, village, or community coverage without an authoritative completeness assessment.
9. Retain source identifiers to support traceability and future reconciliation.

---

## 9. Important Generated Reports

The following reports are available under:

`scripts/location-data/validation-reports-v2/`

| Report | Purpose |
|---|---|
| `all_record_boundary_validation.csv` | Per-record validation of all 785 ADM2 records |
| `all_record_boundary_summary.csv` | Summary of full boundary validation |
| `boundary_name_verification.csv` | Candidate boundary-name comparisons |
| `final_candidate_assessment.csv` | Candidate classifications and review status |
| `final_candidate_assessment_review.csv` | Candidate records prepared for review |
| `canonical_name_review_crosswalk.csv` | Proposed canonical names and reviewer notes |
| `coordinate_verification.csv` | Coordinate verification results |
| `coordinate_discrepancy_manual_review.csv` | Coordinate discrepancies requiring manual review |
| `adm1_00_assignment_state_audit.csv` | ADM1 `00` assignment audit |
| `adm1_00_spatial_assignment_review.csv` | Spatial review of ADM1 `00` records |
| `adm1_00_unmatched_nearest_boundary_verified.csv` | Unmatched records and nearest-boundary diagnostics |
| `od04_populated_place_inventory_summary.csv` | Populated-place inventory summary |
| `outside_coordinate_investigation.csv` | Investigation of coordinates outside named boundaries |
| `structural_issues.csv` | Structural data-quality findings |
| `state_summary.csv` | State-level reconciliation summary |

Earlier validation outputs are stored under:

`scripts/location-data/validation-reports/`

---

## 10. Outstanding Work

The following items remain open:

1. Complete manual review of the 11 ADM2 duplicate candidates.
2. Resolve the 16 coordinate discrepancies.
3. Review the 32 unmatched ADM2 names and approve canonical names only with sufficient evidence.
4. Resolve the four unmatched ADM1 `00` populated-place records.
5. Confirm the exact provenance and licence of the local administrative boundary archive.
6. Assess town and community coverage against an authoritative reference before making completeness claims.
7. Integrate the approved location dataset into the OD-04 implementation once review and source decisions are complete.
8. Confirm that the final location-data scripts and reports are correctly included in the intended Git changeset.

---

## 11. Current Status

The following work has been completed:

- GeoNames Nigeria source inventory.
- Populated-place inventory covering 61,429 records.
- ADM2 reconciliation analysis covering 785 GeoNames records and 774 official LGA polygons.
- Full-record boundary validation.
- Candidate duplicate assessment.
- Canonical-name review crosswalk.
- ADM1 `00` spatial assignment audit.
- OD-04 populated-place inventory and recommendation.
- Dependency pinning for the verification scripts.

The following remain subject to review:

- Final duplicate confirmation.
- Canonical-name approval.
- Coordinate discrepancy resolution.
- Unmatched administrative assignments.
- Exact boundary-source provenance and licensing.
- Final integration and Git review.

**Data integrity status:** Original GeoNames source records remain unchanged. Canonical-name recommendations, duplicate classifications, and spatial administrative assignments remain provisional until the required reviews are completed.