# Hawthorne to Ocean Pond

Static map of two bike routes from Hawthorne, FL to Ocean Pond Campground over FDOT 2025 traffic counts (AADT).
Serve this folder with any web server, e.g. `python3 -m http.server`, and open `index.html`.

- `*.gpx`: the two routes
- `fdot-aadt-2025-florida.geojson.gz`: full statewide 2025 AADT layer from FDOT (21,612 segments)
- `data/`: trimmed layers the page loads (rail trails are in `named-trails.json`)
- `tools/`: how it was built. From an empty folder holding `data/`, `fdot/` and these files as `scripts/`, run
  `dl`, `ov`, `bg`, `graph`, `join`, `pub`, `side`, `final`, then `export <this folder>`.
  Needs `pyarrow shapely pyproj numpy`.

Roads tagged private, service roads and tracks outside the national forest are never used.
"Confirm public" means a road has no private tag but is also absent from FDOT's inventory.
Road and trail data © OpenStreetMap contributors (ODbL), via Overture Maps 2026-12-16.
