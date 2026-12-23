// Linux Australia Annual Report — Typst style
// Prepended to Pandoc-generated .typ files before compilation.
// Font: Cairo (SIL Open Font License) — see assets/fonts/Cairo-LICENSE.txt
// Palette based on the 2024 annual report design.

#set text(font: "Cairo", size: 10pt, fill: rgb("3f3f3f"))
#let laLayout = sys.inputs.at("layout", default: "default")
#let laPageStart = int(sys.inputs.at("page-start", default: "1"))
// Faint logo watermark on Markdown pages. Override with #set page(background: none).
#let la-watermark = box(width: 20cm, height: 6cm)[
  #image("/assets/branding/linux-australia-logo.png", width: 20cm)
  #place(top + left, rect(width: 20cm, height: 6cm, fill: white.transparentize(45%)))
]
#set page(
  margin: (x: 2cm, y: 2cm),
  fill: white,
  columns: if laLayout == "separator" { 1 } else { 2 },
  numbering: "1",
  number-align: bottom + right,
  background: place(bottom + left, dx: 1cm, dy: -1cm, la-watermark),
)
#counter(page).update(laPageStart)

// Report palette (2024 design)
#let la-dark = rgb("3f3f3f")
#let la-mand = rgb("f26d58")
#let la-orange = rgb("f58220")
#let la-yellow = rgb("ffc72c")
#let la-cream = rgb("f7f2e9")
#let la-light = rgb("fde3c8")

// blue #8ccecd
// orange f47821
// mandarin f26d58
// green b7d134
// 7cd5d0

// Heading styles
#show heading.where(level: 1): it => {
  if laLayout == "separator" {
    set text(size: 48pt, weight: "bold", fill: la-orange)
    align(center + horizon, it)
  } else {
    set text(size: 24pt, weight: "bold", fill: la-orange)
    set block(above: 1.6em, below: 0.8em)
    it
  }
}

#show heading.where(level: 2): it => {
  set text(size: 16pt, weight: "bold", fill: la-yellow)
  set block(above: 1.2em, below: 0.8em)
  it
}

#show heading.where(level: 3): it => {
  set text(size: 16pt, weight: "bold", fill: la-dark)
  set block(above: 1.2em, below: 0.4em)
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
