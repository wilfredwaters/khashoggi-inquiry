# Thirteen Fifteen: The Killing of Jamal Khashoggi

A 3D replay of the UN Special Rapporteur's inquiry (A/HRC/41/CRP.1, 2019)
and later reporting: 48 events and 30 journeys, from the spyware in Montreal
to the closed trials. Content warning: murder. The killing is not shown.

    python3 tools/fetch_geo.py   # roads and buildings, once
    python3 tools/build.py       # data/*.csv -> data/evidence.db -> data.js
    python3 -m http.server       # then open localhost:8000

`movement.start_basis` and `end_basis` say whether each time comes from the
report, the press, flight tracking or our own estimate. Routes are not the
actual routes: great circles for flights, today's directions for roads.

Engine: CesiumJS. Vehicle models in `models/`: God's Eye View by Bilawal
Sidhu, MIT license. Buildings and roads: (c) OpenStreetMap contributors.
