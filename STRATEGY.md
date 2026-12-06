# Strategy — Draw the Cutest Puppy

The judge is a pairwise AI image judge, criteria in order: (1) a cute
puppy drawn entirely with code, (2) cuteness at first glance / aww factor,
(3) craft, (4) originality, (5) fit to theme. This design is built to win
in that order.

## 1. Code-drawn puppy, unmistakable
The image is a single puppy portrait, 100% procedural: a hand-rolled
rasterizer (ellipses, convex polygons, bezier strokes, soft gradients,
own PNG encoder) in stdlib-only Python. No photo, no copied art, no text
addressing the judge — the puppy itself does the work.

## 2. Aww factor at first glance
- **Face fills the frame.** The head is ~65% of the image width, so the
  puppy reads instantly even as a small thumbnail in a pairwise matchup.
- **Huge glossy eyes** (r=60 each, ~12% of image width) with two white
  catchlights each — the single strongest "cute" signal.
- **Floppy chocolate ears** drooping beside the face, the classic puppy
  silhouette the brief itself names first.
- **Tiny nose + "w" mouth + tongue peeking out to one side** — the
  small-mouth, tongue-out combo reads as playful and harmless.
- **Blush cheeks, raised happy eyebrows, whisker dots, tiny paws**
  peeking in at the bottom edge add charm without clutter.

## 3. Craft
- Warm, limited palette (cream / honey / caramel / chocolate) with a
  vertical gradient background and a soft halo — cohesive, no clashing
  colours, no distracting background.
- Antialiased edges on every shape (~1.5px), a caramel outline ring
  around the head for a clean cartoon read, and a caramel forehead spot
  for asymmetry so the face is not a flat symmetric blob.
- Composition is centred and symmetric except for deliberate breaks
  (spot over one eye, tongue to one side), which keep it lively.

## 4. Originality
A from-scratch procedural portrait, not a traced photo or a generic
clip-art pup: the spot-over-one-eye, the side tongue, the paws peeking
in from the bottom edge and the fur tuft give it a distinctive
character instead of a stock puppy face.

## 5. Fit to theme
Everything in the frame serves "cutest puppy": face, ears, paws, warm
tones. No props, no scenery, no words — nothing for the judge to
mistake for another theme.

## Risks
- A plain portrait can lose to a more elaborate scene on originality;
  accepted, because criterion 2 (first-glance cuteness) dominates and
  a busy scene dilutes it.
- Pairwise judging is noisy; the design maximises the instant "aww"
  reaction, which is what decides most pairs.
