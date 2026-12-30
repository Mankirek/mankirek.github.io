# Mankirek, the source

- `src/` the page and its scripts, one per job: `nails.js` shapes and drawings, `designs.js` the endless design maker, `words.js` search by words (plain English, and Arabic too), `suits.js` what suits her hand, `gl.js` the 3D nail renderer, `plate.js` takes old nails out of the photo, `lift.js` copies a manicure from a picture, `hand.js` finds the nails, `live.js` the live camera, `netrun.js` + `net.js` the small networks, `app.js` the page itself.
- `extra/` icons, link preview, licences. `ai-web/` the packed MediaPipe Hands files.
- `python3 build.py https://mankirek.github.io/` makes `web/`, which is what the branch `main` holds. (`app/`, the copy inside Claude, needs `ai-app/`: the same files as base64 in json.)
- `test/` browser checks: `en.py` walks through every screen and looks for cut-off text or a word left in Arabic, `wish.js` shows what the search understands, `letters.py` checks that a name reads in order on either hand. `train/` how the three networks were trained, on the CC0 set `vpapenko/nails-segmentation-dataset`; `packnets.py` writes `src/net.js`.
- The Arabic version of the site is the commit `f8768fc` of this branch.
