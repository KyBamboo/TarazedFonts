# Tarazed Fonts

Twenty original typefaces, drawn entirely by code. Free for personal and commercial use.

**[Try them all in your browser](https://kybamboo.github.io/TarazedFonts/)**: type your own text, change the size and see every character.

![All twenty fonts](images/overview.png)

## The fonts

<!-- fonts:start -->
| Font | Preview | What it is |
| --- | --- | --- |
| **Sans** | <img src="images/sans.png" width="420" alt="Clear for launch"> | Clean everyday sans for text, labels and menus. |
| **Mono** | <img src="images/mono.png" width="420" alt="if (id != 0) { }"> | Fixed-width coding font with a slashed zero and distinct 1, l and I. |
| **Slab** | <img src="images/slab.png" width="420" alt="The Morning Post"> | Square-serifed workhorse, half typewriter, half poster. |
| **Round** | <img src="images/round.png" width="420" alt="Bubble Tea"> | Fat, friendly strokes with fully rounded ends. |
| **Wide** | <img src="images/wide.png" width="420" alt="ORBITER 07"> | Extended square-round letters with an instrument-panel look. |
| **Poster** | <img src="images/poster.png" width="420" alt="Tonight Only"> | Tall, tight and heavy, made for headlines. |
| **Didone** | <img src="images/didone.png" width="420" alt="Bon Voyage"> | High-contrast serif with hairlines and ball terminals. |
| **Deco** | <img src="images/deco.png" width="420" alt="Grand Hotel"> | Hairline geometry with low waists and wide round bowls. |
| **Western** | <img src="images/western.png" width="420" alt="Wanted Alive"> | Wanted-poster slab with thick feet and thin stems. |
| **Varsity** | <img src="images/varsity.png" width="420" alt="Home Team 42"> | Cut-corner athletic block with slab feet. |
| **Stencil** | <img src="images/stencil.png" width="420" alt="FRAGILE No. 6"> | Crate-marking letters with real bridges, so every letter and number can be cut out. |
| **Inline** | <img src="images/inline.png" width="420" alt="Cinema Royal"> | Bold letters with a line engraved down the middle. |
| **Shadow** | <img src="images/shadow.png" width="420" alt="Big Top!"> | Hollow faces on solid drop blocks. Use it large. |
| **Draft** | <img src="images/draft.png" width="420" alt="SECTION A-A 1:20"> | Slanted single-weight lettering from the drawing board. |
| **Trace** | <img src="images/trace.png" width="420" alt="VIA GND 3V3"> | Circuit-board traces: 45-degree corners and a via on every loose end. |
| **Marker** | <img src="images/marker.png" width="420" alt="back in 5 minutes"> | Felt-pen handwriting. Three versions of every letter rotate as you type. |
| **Blackletter** | <img src="images/blackletter.png" width="420" alt="Guild of Smiths"> | Broad-nib gothic with diamond feet. |
| **Pixel** | <img src="images/pixel.png" width="420" alt="PRESS START"> | Chunky two-pixel strokes. Sharpest at multiples of 10 px. |
| **Dot** | <img src="images/dot.png" width="420" alt="DEPART 07:15"> | 5 x 7 LED matrix, one round lamp per dot. |
| **Segment** | <img src="images/segment.png" width="420" alt="12:45:08 UTC"> | Sixteen-segment display. Lowercase types capitals. |
<!-- fonts:end -->

Nineteen of the fonts cover the same 240 characters: all of ASCII, accented letters for Western European languages, currency, fractions, arrows, and the symbols engineers need (Ω µ ° ± π Δ Σ θ λ φ √ ∞ ≈ ≠ ≤ ≥). **Segment** covers what sixteen segments can show: capitals, numbers and most punctuation. Lowercase and accented letters display as plain capitals.

## Install

**Windows:** download the files in [`fonts/ttf`](fonts/ttf), select them, right-click and choose **Install**.

**macOS:** open the `.ttf` files and click **Install** in Font Book.

**Linux:** copy the `.ttf` files to `~/.local/share/fonts` and run `fc-cache -f`.

**Web:** use the `.woff2` files in [`fonts/webfonts`](fonts/webfonts):

```css
@font-face {
  font-family: "Tarazed Trace";
  src: url("fonts/webfonts/TarazedTrace-Regular.woff2") format("woff2");
}
h1 { font-family: "Tarazed Trace", sans-serif; }
```

## Extras

- **Marker** holds three drawings of every letter and number. Apps that support contextual alternates (browsers, Word, Adobe apps) rotate through them so repeated letters never match. In Word, turn on *Use Contextual Alternates* in the Font dialog's Advanced tab.
- **Dot** and **Segment** have an "everything lit" glyph at `U+E000`. Set it in a pale color behind your text to get the unlit lamps.
- **Pixel** cells are a tenth of the font size, so it is sharpest at 10, 20, 30... px.
- Figures are all the same width in every font, so columns of numbers line up.

## Build from source

```sh
pip install -r requirements.txt
python build.py               # all twenty
python build.py Sans Trace    # just these
python make_site.py           # preview images, web page and the table above (needs Pillow)
```

| File | What is in it |
| --- | --- |
| `src/tarazed/engine.py` | Sweeps a pen along a letter's centre line to make its outline |
| `src/tarazed/letters.py`, `symbols.py` | The centre lines for every character |
| `src/tarazed/styles.py` | The settings for 15 of the fonts: weight, width, contrast, corners, serifs |
| `src/tarazed/effects.py` | Stencil bridges, inline, drop shadow and vias |
| `src/tarazed/pointfont.py` | Marker and Blackletter, written as strings of points |
| `src/tarazed/matrix.py`, `segment.py` | Pixel, Dot and Segment |
| `src/tarazed/spacing.py`, `assemble.py` | Side bearings and kerning, measured from the shapes |
| `src/tarazed/catalog.py` | Names, descriptions and the `Tarazed` prefix |

To make a new font, copy an entry in `styles.py`, change the numbers, and add a line for it in `catalog.py`. To rename the whole set, change `PREFIX` in `catalog.py` and rebuild.

## License

[SIL Open Font License 1.1](OFL.txt). Use the fonts in anything you like, including commercial work, and bundle or modify them freely. The fonts can't be sold on their own.
