// Linux Australia Annual Report — Typst style
// Prepended to Pandoc-generated .typ files before compilation.
// Font: Cairo (SIL Open Font License) — see assets/fonts/Cairo-LICENSE.txt
// Palette based on the 2024 annual report design.

#set text(font: "Cairo", size: 10pt, fill: rgb("3f3f3f"))
#set page(margin: (x: 2cm, y: 2cm), fill: white, columns: 2)

// Report palette (2024 design)
#let la-dark = rgb("3f3f3f")
#let la-orange = rgb("f58220")
#let la-yellow = rgb("ffc72c")
#let la-cream = rgb("f7f2e9")
#let la-light = rgb("fde3c8")

// Heading styles
#show heading.where(level: 1): it => {
  set text(size: 22pt, weight: "bold", fill: la-dark)
  set block(above: 1.5em, below: 0.8em)
  it
}

#show heading.where(level: 2): it => {
  set text(size: 16pt, weight: "bold", fill: la-orange)
  set block(above: 1.2em, below: 0.6em)
  it
}

#show heading.where(level: 3): it => {
  set text(size: 13pt, weight: "bold", fill: la-dark)
  set block(above: 1em, below: 0.4em)
  it
}

// Links
#show link: it => {
  set text(fill: la-orange)
  it
}

// Table styling: coloured header row, subtle borders
#set table(
  fill: (x, y) => if y == 0 { la-light } else { none },
  stroke: 0.5pt + rgb("999999"),
  inset: 6pt,
)
