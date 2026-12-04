# How the renders were made

Each file here is a 4:1 cut (960x240, greyscale) from one 1536x1024 image made by an image
model (OpenAI's image generation, run through the Codex CLI). The model was given one
reference picture, the theme's published collage (`docs/assets/art/<theme>-bottom.png`)
on its ground colour, cropped to 120x72 px around the rectangle from issue #6 and enlarged
ten times without smoothing, and this prompt:

> The attached reference is a low-resolution, three-tone dithered pixel-art crop of a carved marble statue fragment: a close-up of one eye with its brow and lids. LIGHTNOTE
>
> Make a clean, high-resolution, undithered version of exactly this: the same statue, the same eye, the same viewing angle and tilt, the same light direction and the same shadow shapes, as a photographic greyscale render of white carved marble with soft studio lighting and deep shadows. Keep the layout of the reference: the eye sits where it sits in the reference, with the brow above and the cheek below. Where the reference shows other fragments or empty ground at its edges, continue the marble face instead, so the marble fills the whole frame edge to edge.
>
> Wide landscape format (3:2). Greyscale only. No dithering, no pixels, no halftone, no frame, no border, no text, no extra objects, no pupils or painted irises that the reference does not have.

`LIGHTNOTE` was, for the thirteen dark themes:

> In this reference the darkest colour is both deep shadow and empty ground, the mid colour is mid-tone marble and the palest colour is lit marble.

and for the five light ones (Demeter, Apollo, Artemis, Hestia, Caduceus):

> In this reference the pale background colour is also the brightest marble highlight, the mid colour is mid-tone marble and the darkest colour is deep shadow.

One more paragraph was added at the end. First attempt, every theme but Helios:

> Keep the eye readable: the upper lid, lower lid and eyeball must stay clearly visible in mid-greys with a crisp lit edge on the lids, not sink into solid black, even where the reference is very dark around the eye. The brow may still cast a shadow.

Second attempt for Helios, Selene and Hades, whose eye sank into the brow's shadow:

> Light the eye itself: the eyeball and both lids must be clearly visible, in pale and mid greys with crisp lit edges, against a darker socket and a brow that still casts its shadow as in the reference. The eye must not sink into black, even where the reference is very dark around it.

Medusa (the third image made; the first lost the slit pupil):

> This is a Gorgon's eye: wide open, with a carved vertical slit pupil like a snake's across a round eyeball, exactly as in the reference. Light the eyeball itself: it must be the brightest thing near the centre of the image, pale against the darker socket around it, with the slit pupil a crisp dark line. The upper and lower lids stay clearly visible with lit edges. Do not let the eye sink into shadow.

Nyx (third attempt; the first had a blank eyeball where the collage has an iris, the second a stare):

> The eye is open under a veil, as in the reference, with a calm, heavy-lidded, level gaze, not startled: the upper lid covers the top of the iris. The eyeball carries a large carved iris, a raised ring that fills most of the visible eyeball, with a shallow drilled pupil at its centre. Light the eyeball itself so it is pale against the dark socket; the folds of the veil run diagonally across the right side as in the reference.

Hestia (second attempt; the first opened an eye that is lowered and almost closed in the collage):

> The eye is downcast and almost closed, as in the reference: a heavy, smooth upper lid lowered over the eye, meeting the lower lid in one long dark curved line near the bottom of the eye, with no open eyeball showing. A calm, modest, lowered gaze. The lid is the palest area near the centre; the crease above it and the line where the lids meet are dark and crisp. The edge of a veil or hood falls diagonally down the right side as in the reference.

`crops.json` records which attempt each theme uses and the box cut from it: `cx`, `cy` are
the box's centre and `w` its width, as fractions of the 1536x1024 image; the box is 4:1.
The full-size images are not in the repository.
