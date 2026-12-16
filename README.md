# Thirteen Fifteen: The Killing of Jamal Khashoggi

A 3D replay of the UN Special Rapporteur's inquiry (A/HRC/41/CRP.1, 2019)
and later reporting: 48 events and 30 journeys, from the spyware in Montreal
to the closed trials. Content warning: murder. The killing is not shown.

Live: https://wilfredwaters.github.io/khashoggi-inquiry/

    python3 tools/fetch_geo.py   # roads and buildings, once
    python3 tools/build.py       # data/*.csv -> data/evidence.db -> data.js
    python3 -m http.server       # then open localhost:8000

`movement.start_basis` and `end_basis` say whether each time comes from the
report, the press, flight tracking or our own estimate. Routes are not the
actual routes: great circles for flights, today's directions for roads.

Engine: CesiumJS. Vehicle models in `models/`: God's Eye View by Bilawal
Sidhu, MIT license. Buildings and roads: (c) OpenStreetMap contributors.

## From report to app

    report.pdf --extract_report.py--> report.json   text by paragraph
                --AI reads, a person checks--> event, movement, place, person, anchor .csv
                --fetch_geo.py--> geo.json          roads, buildings
                --build.py--> evidence.db --> data.js --> index.html

`anchor.csv` ties a phrase in a paragraph to a moment and a camera view, so
scrolling the text drives the map. The build stops if a phrase is not in the
report, a source is missing or someone is in two places at once.

## Arcs and tour

Arcs are a 4 px line with a 20 px arrowhead at the tip, the standard
across GIS for Equity apps; both ends are named. "Take the tour" walks
through each control (`tour.js`, shared by every GIS for Equity app;
steps in `tour-steps.js`).
