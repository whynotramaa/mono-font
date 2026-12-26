# Octate Mono

A code font that highlights, counts and computes. No JavaScript, no plugin. The font file does all of it.

```
you type                      you see
12*7=                         12*7=84
1766680000                    1766680000 · 2025-12-25 16:26Z
color: #ff5733                the # becomes a chip of that color
f(a[b{c}])                    each bracket depth gets its own color
// TODO fix this              TODO in red, the rest of the line tinted
ghp_notARealKey1234567        ghp_██████████████████
```

Copying always gives you the text you typed, never the text the font drew.

## Fonts

| Font | Size | What is in it |
|---|---|---|
| Octate Mono | 80 KB | Every feature except math and dates |
| Octate Mono Calc | 147 KB | Every feature |

Ready-made files are in `dist/`.

## Features

| Set | Name | On by default |
|---|---|---|
| `ss12` | Rainbow brackets | yes |
| `ss13` | Syntax ink, for strings and comments | yes |
| `ss14` | Code smells | yes |
| `ss15` | Hex swatches | yes |
| `ss16` | Digit groups | no |
| `ss17` | Streamer mode, which hides keys on screen | no |
| `ss18` | Live math, Calc only | no |
| `ss19` | Epoch dates, Calc only | no |
| `ss20` | Hidden characters | no |

## Use it on a page

```css
@font-face {
  font-family: "Octate Mono";
  src: url("OctateMono-Regular.woff2") format("woff2");
}

code {
  font-family: "Octate Mono", monospace;
}
```

To choose features yourself, turn the defaults off and name the ones you want:

```css
code {
  font-feature-settings: "calt" 0, "ss12" 1, "ss16" 1;
}
```

There are six palettes: Paper, Dusk and Contrast, each in light and dark. Use palette numbers 0 to 5:

```css
@font-palette-values --dusk-dark {
  font-family: "Octate Mono";
  base-palette: 3;
}

code {
  font-palette: --dusk-dark;
}
```

## How it works

A font can swap one drawing for another based on its neighbors. Octate chains many of those swaps together.

```
text  ->  find colors  ->  follow strings and brackets  ->  paint  ->  work out answers
```

To follow brackets, the font drops an invisible marker after each one. Later steps look only at the markers, so it does not matter how much text sits between two brackets.

```
text       f  (  a  ,  b  [  i  ]  )
markers       1           2     1  0
```

Math works the way it does on paper: one digit at a time, carrying as it goes.

## Build it

```sh
python -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/python -m octate
.venv/bin/pytest
```

The build stops with an error if a font gets too big, too slow or too hard to read, or if a browser would refuse to load it.

```
config/     word lists, colors and limits
octate/      the build, with one file per feature
tests/      examples, plus random text checked against plain Python
site/       the demo page
dist/       finished fonts
```

To add a code smell or a key prefix, edit the lists in `config/` and build again.

To see the demo, run `python -m http.server --directory site` and open `localhost:8000`.

## Limits

- Browsers shape one line at a time, so bracket depth and block comments start over on each line.
- An editor that splits a line into colored pieces may hide the neighbors a feature needs.
- Streamer mode only changes what is drawn. The real key is still in the page and in anything you copy.
- Python's `//` division looks like a comment.
- Live math takes whole numbers up to four digits, one operator, and division by 1 to 9.
- Any 10 digit number from 1000000000 to 4102444799 looks like a date to `ss19`.

## License

The fonts are based on [Space Mono](https://github.com/googlefonts/spacemono) by Colophon Foundry and use the [SIL Open Font License](OFL.txt). Demo icons come from [Rune Icons](https://www.runeicons.com/), under the Apache License 2.0.
