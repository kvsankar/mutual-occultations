# Ganymede Eclipses Io: 24 December 2026

This is for anyone who wants to see, in a video or in Stellarium, what a mutual
event of Jupiter's moons looks like. On the night of 24 December 2026 in India,
Ganymede's shadow crosses Io. Io fades, almost disappears at 23:31 IST, and then
brightens again.

It is a mutual **eclipse** (the shadow of one moon falls on another), not an
occultation (one moon passes in front of another). From Earth, Io and Ganymede
stay about 42 arcseconds apart.

![Four moments of the eclipse, at 23:22, 23:28, 23:31 and 23:40 IST. The dot of Io beside Ganymede disappears at 23:31 and is back at 23:40. Close-ups below show the shadow crossing Io.](assets/preview.png)

*Top: Jupiter and its four moons as in a small telescope. Bottom: Io, highly
magnified, at the same times. The pictures come from the video.*

## Timings

| Time (IST) | What happens |
|---|---|
| 23:21:30 | The outer shadow (penumbra) reaches Io |
| 23:24:40 | The dark inner shadow (umbra) reaches Io |
| 23:31:25 | Io is faintest, with about 1% of its light left |
| 23:38:00 | The umbra leaves Io |
| 23:41:00 | The eclipse ends |

The umbra never covers Io completely, so there is no second or third contact.
At Io the umbra has a radius of about 1798 km, Io has a radius of 1822 km, and
their centres pass 285 km apart.

The timings are the same everywhere on Earth to within a second. From
Bengaluru, Jupiter is about 24° above the eastern horizon at 23:31.

`compute.py` gives 0.5% of the light at minimum, a drop of 5.7 magnitudes. It
assumes a uniformly bright Sun and Io, so the real minimum can differ slightly.

## What you see

You see Jupiter with four dots, its moons, in a line. Io is the outermost dot
on one side, next to Ganymede. Io fades and then disappears for about two
minutes around 23:31, so three dots are left. Then it comes back.

- **Small telescope, about 50x:** the best simple choice. A larger telescope
  can still show Io at 23:31 as a very faint dot.
- **Binoculars:** difficult. Io is only 42 arcseconds from Ganymede and 2
  arcminutes from Jupiter. Use a tripod and the highest power you have.
  Hand-held 10x binoculars will probably not separate Io from Ganymede.

## Watch the video

- Phones: [video/io-eclipse-2026-12-24-portrait.mp4](video/io-eclipse-2026-12-24-portrait.mp4)
  (1080x1920, large text)
- Computers: [video/io-eclipse-2026-12-24.mp4](video/io-eclipse-2026-12-24.mp4)
  (1920x1080)

Each video runs for 100 seconds and has no sound. It shows the four dots first,
and then a close-up of Io that explains why it fades. The last 3 seconds show
the logo of the Bangalore Astronomical Society (BAS).

## Run it in Stellarium

1. Install [Stellarium](https://stellarium.org/). The script was tested with
   version 25.2 on Windows.
2. Copy `io-eclipse-2026-12-24.ssc` to the scripts folder. On Windows, run:

   ```powershell
   Copy-Item io-eclipse-2026-12-24.ssc (New-Item -ItemType Directory -Force "$env:APPDATA\Stellarium\scripts")
   ```

   The folder is `~/Library/Application Support/Stellarium/scripts` on macOS
   and `~/.stellarium/scripts` on Linux.
3. Start Stellarium, press **F2**, and open the **Scripts** tab.
4. Select **Ganymede eclipses Io (24 December 2026)** and run it.

For another city, change `CITY`, `LON`, `LAT` and `ALT` at the top of the
script. The altitude in the last caption is for Bengaluru.

Stellarium does not dim Io's dot when another moon eclipses it. The script
hides Stellarium's moons in the four-dot view and draws them itself, with Io
dimmed by the values from `compute.py`. In this view Io vanishes when it is 3.5
magnitudes fainter than normal. If you stop the script early, restart
Stellarium to get its normal settings back.

In the close-up, Io looks smaller in Stellarium than in the video, because
Stellarium normally limits the zoom. To match the video, set
`min_fov = 0.0008` in the `[navigation]` section of Stellarium's `config.ini`.

## Rebuild

Recompute the timings from JPL Horizons positions:

```powershell
uv run compute.py
```

Record the videos again (Windows, needs `ffmpeg`, about 5 minutes each):

```powershell
uv run record.py
```

```powershell
uv run record.py --portrait
```

## License

- **Python files** (`compute.py`, `record.py`, `end_card.py`): MIT License, see
  [LICENSE](LICENSE).
- **Stellarium script** (`io-eclipse-2026-12-24.ssc`): public domain.
- **BAS logo** (`assets/bas_logo_white.png`, also at the end of both videos):
  belongs to the Bangalore Astronomical Society. Neither statement above covers
  it.
- **Videos and preview picture:** the MIT License does not cover them.
