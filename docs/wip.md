# Work in Progress

## State

- `io-eclipse-2026-12-24.ssc`: Stellarium tour of the eclipse of Io by Ganymede.
- `video/io-eclipse-2026-12-24.mp4`: recording of the tour, 1920x1080, 100 s.
- `video/io-eclipse-2026-12-24-portrait.mp4`: phone version, 1080x1920. The
  script chooses the layout from the window shape.
- `compute.py`: contact times and light curve from JPL Horizons. The `LIGHT`
  table in the Stellarium script is its output.
- `end_card.py`: adds the BAS logo as the last shot; `record.py` calls it.
  `assets/bas_logo_white.png` is a 1600 px copy of
  `bas-org-in/bas-www/public/files/bas_logo_white.jpg`.
- `record.py`: records the video. `--preview` makes a contact sheet.
- The repository is `kvsankar/mutual-occultations` on GitHub, private.

## Findings

- The event at 23:31 IST is an eclipse (3E1), not an occultation. JPL positions
  show no moon-on-moon occultation from 21:30 to 01:30 IST that night.
- The BAA 2026-27 table omits it. The table lists only events visible from
  Greenwich.
- Stellarium loads the surface texture of a moon 1-2 s after first drawing it,
  so the script loads the textures first.
- Stellarium 25.2 keeps Io at magnitude 5.63 during the eclipse, so the script
  draws the four-dot view itself. The 3.5-magnitude vanishing limit is an
  estimate for 50 mm binoculars, not a measured value.

## Next

Nothing is planned.
