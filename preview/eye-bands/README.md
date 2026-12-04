# Eye bands, a set to look at (issue #6)

A candidate for the sidebar floor: one band per theme, showing the eye of the main fragment
of that theme's collage. Nothing in the plugin uses these files. Whether a band replaces
the 1x collage step is still open; see [issue #6](https://github.com/Adolanium/hermes-pantheon/issues/6).

![All eighteen bands on their theme grounds](sheet.png)

Against the crops that the rectangles from the issue take out of the published collage:

![Each band beside the crop at the rectangle from issue #6](compare.png)

## What they are

- `<theme>.png`: 120x30 px (4:1), in the inks of that theme's collage, with the level
  nearest the ground transparent, as in the collage. At a 260px sidebar the band is 240px
  wide, which is these pixels at exactly 2x, the scale the collage and the bust are drawn at.
- `bands.json`: size and inks of each band, and the rectangle from the issue it answers to.
- `sheet.png`, `compare.png`: the two pictures above.
- `make_bands.py`: writes all of the above from `renders/`. Same result on every run.
- `renders/`: the clean greyscale close-ups the bands are dithered from, and how they were made.

## How they were made

The flat, undithered collage sources were not at hand, so the bands are not cuts of the
collage. For each theme an image model redrew the eye region of the published collage as a
clean greyscale marble render (`renders/README.md` has the prompt), and `make_bands.py`
reduced and dithered that render to the theme's inks: three levels, two for Nyx,
Floyd-Steinberg error diffusion. They show the same fragment and the same eye as the
rectangles in the issue, by [Taelyos](https://github.com/Taelyos), which were the reference
for every band; the pixels are new.

## In the sidebar

With a file per theme the prototype's CSS from the issue gets simpler: every band is 4:1, so
`aspect-ratio: 4 / 1`, `background-size: 100% auto` and no `background-position` arithmetic,
and the floor under the session list is the same for every theme at a given width.

## Weakest

- **Selene, Hestia.** Both eyes are lowered and almost closed in the collage, so the band
  shows a lid and the line where the lids meet, not an open eye. Hestia's also fades into
  the ground at its right end.
- **Dionysus.** Half-lidded; the lids read, the eyeball barely.
- **Nyx.** One ink, so the carved iris of the collage is lost; the eyeball is a plain disc.
