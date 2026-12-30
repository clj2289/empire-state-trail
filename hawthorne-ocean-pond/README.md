# Rodman to Southwood

Static map of seven bike routes from Rodman Campground (near Palatka, FL) to Southwood in Tallahassee, over FDOT 2025 traffic counts (AADT).
Serve this folder with any web server, e.g. `python3 -m http.server`, and open `index.html`.

- `foster.gpx`: nights at the Holiday Inn Express in Starke, Stephen Foster State Park and the Best Western Plus in Madison, then Tram Road into Southwood.
- `starke.gpx`: the route the page opens on, from the Best Western in Starke. Made by `tools/starke.py`, which runs last.
- `white-springs.gpx`: the same route from the Suwannee Bicycle Association in White Springs on.
- `fosterbw.gpx`: the same, but at the Best Western in Starke.
- `low.gpx`: fewest cars per mile. `paved.gpx`: more cars, little dirt. `pond.gpx` and `pondpaved.gpx`: the same two by Ocean Pond Campground.
- `fdot-aadt-2025-florida.geojson.gz`: full statewide 2025 AADT layer from FDOT (21,612 segments)
- `data/`: trimmed layers the page loads (rail trails are in `named-trails.json`)
- `tools/`: how it was built. From an empty folder holding `data/`, `fdot/` and these files as `scripts/`, run
  `dl`, `ov`, `bg`, `graph`, `join`, `pub`, `side`, `final`, then `export <this folder>`.
  Needs `pyarrow shapely pyproj numpy`.

Roads tagged private, service roads and tracks outside Osceola National Forest are never used.
Unpaved Ocala National Forest roads are never used, and known dirt elsewhere is strongly avoided.
"Confirm public" means a road has no private tag but is also absent from FDOT's inventory.
Road and trail data © OpenStreetMap contributors (ODbL), via Overture Maps 2026-12-16.
