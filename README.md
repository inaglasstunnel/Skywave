# Skywave

One night at a 970 kHz transmitter site in eastern Colorado. A short branching
visual novel in Ren'Py. ~30–45 min. Three endings.

Two things in here are physics rather than sound design:

- **The guy-wire tone** is an aeolian tone from vortex shedding. Strouhal:
  `f = St·V/D`, with St ≈ 0.2 for a cylinder. A 3/4″ guy in a 7–19 m/s wind
  sings roughly 105–180 Hz, and the pitch tracks the gusts because V is in the
  numerator. Measured back off the rendered file: median 129 Hz, which
  back-solves to 12.3 m/s — the mean wind speed the generator was given.
- **The band** is simulated skywave: several distant stations sharing one
  frequency, each with its own slow selective-fading cycle, plus heterodyne
  whistles from carriers a few hundred Hz apart, over atmospheric crackle.

## Mechanics worth knowing

- The instrument panel has **real hotspots**. What you examine is what you know.
- The log menu only offers what you actually observed, and the ending menu only
  offers what you wrote down. The gate is the record you kept, not a hidden score.
- **The last log entry is typed by you** and goes into the book.

## Build the APK from a phone

Push this folder to a GitHub repo. `.github/workflows/build-apk.yml` builds it
on GitHub's Linux runners — installs Ren'Py + RAPT + the Android SDK, generates
its own signing key, and uploads the APK as an artifact. Actions tab → newest
run → **Skywave-apk** at the bottom.

Token needs **`repo` and `workflow`** scopes.

```sh
cd ~/skywave
git init && git add . && git commit -m "Skywave"
git branch -M main
git remote add origin https://<user>@github.com/<user>/skywave.git
git push -u origin main
```

## Or run on desktop

Ren'Py 8.x SDK → Add Existing Project → point at this folder → Launch Project.

## Colophon

Art: procedurally drawn with Pillow — near-black plains night, instrument glow,
one red thing at the top of a tower. Audio: additive/subtractive synthesis in
numpy + scipy. Words and code written for this project.
