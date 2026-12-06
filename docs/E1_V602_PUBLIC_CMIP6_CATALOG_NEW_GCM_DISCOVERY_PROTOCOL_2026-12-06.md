# E1 v6.02 — Public CMIP6 catalog candidate discovery (no climate targets read)

This is **metadata discovery**, not a prospective independent SSP model test.

The public Pangeo/ESGF Google Cloud CSV catalog lists original CMIP6 Zarr storage references and searchable fields including `source_id`, `experiment_id`, `member_id`, `table_id`, `variable_id`, `grid_label`, and `zstore`. Source: [Pangeo CMIP6 Google Cloud catalog documentation](https://gallery.pangeo.io/repos/pangeo-gallery/cmip6/basic_search_and_load.html) and [Pangeo access instructions](https://pangeo-data.github.io/pangeo-cmip6-cloud/accessing_data.html).

**Strict v6.02 discovery:**

1. Fetch only `https://storage.googleapis.com/cmip6/cmip6-zarr-consolidated-stores.csv` with a bounded byte read; SHA256 the exact downloaded catalog text.
2. Filter `table_id=day`, `variable_id=tas`, and experiment labels `historical`, `ssp245`, `ssp585`. Do not open any of the listed Zarr stores.
3. Require all three experiments have exactly matched `source_id`, `member_id`, `grid_label`. Exclude existing AWI-CM-1-1-MR, BCC-CSM2-MR, CAMS-CSM1-0 previously evaluated future-SSP model source IDs.
4. Show at most 20 matched catalog triples, with exact as-catalogued Zarr URLs and duplicate version counts. Do **not** invent 2060s coverage, native units, calendars, checksum, new-model compatibility or access audit attestation.
5. Even with catalog hits, reject any report that the data source has already been authenticated, that unseen target dates were independently verified, or that FNO predictive skill has been tested.

**New-source eligibility is a separate stronger gate** implemented in v6.01: the candidate must have an independently verified original source SHA256 and access history attestation, known calendar, exact period coverage, consistent grid, an authenticated usable forecast checkpoint/harmonization policy and a genuinely unused predeclared experiment.

v6.02 may discover plausible new GCM source names for later screening; it cannot itself set `CANDIDATE_METADATA_ONLY_NOT_DATA_VERIFIED` in v6.01, because the public catalog does not authenticate full target bytes or researchers' access history.

GitHub Actions [v6.02](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/workflows/e1-cmip6-v602-public-catalog-new-gcm-discovery.yml) runs the metadata discovery. On external catalog retrieval failure, CI should fail visibly rather than silently manufacture candidates.

**Scientific warning:** Existing 2040/2050 SSP projections are not new blind evaluation data. Even original predeclared future SST/SSP paths that were not previously opened must be carefully audited before any new claim of prospective independent forecasting skill.
