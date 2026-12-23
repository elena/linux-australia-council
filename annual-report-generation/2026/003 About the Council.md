---
title: About the Council
order: 3
---

```{=typst}
#set page(columns: 1)
```

# Council

The Council met fortnightly through 2026. Minutes are published on the Linux Australia website.

The Council had a productive face-to-face meeting in Canberra in June.

The Linux Australia Council for 2026 comprised the following members:

```{=typst}
#let card(name, role, body) = align(center)[
  #body
  #v(1.5mm)
  #text(size: 11pt, weight: "bold", fill: la-dark)[#name]
  #v(0.8mm)
  #text(size: 9pt, fill: la-dark)[#role]
]

#let card-empty(name, role) = align(center)[
  #box(width: 22mm, height: 22mm)
  #v(1.5mm)
  #text(size: 11pt, weight: "bold", fill: la-dark)[#name]
  #v(0.8mm)
  #text(size: 9pt, fill: la-dark)[#role]
]

#let photo(path) = image(path, width: 22mm, height: 22mm)

#grid(
  columns: (1fr, 1fr),
  gutter: 5mm,
  card("Joel Addison", "President", photo("../2026/assets/profile-pics/round/addison-joel.png")),
  card("Jenny Cox", "Vice-President (until 9-Sep-2026)", photo("../2026/assets/profile-pics/round/cox-jenny.png")),
  card("Neill Cox", "Secretary (until 9-Sep-2026),\nVice-President (from 9-Sep-2026)", photo("../2026/assets/profile-pics/round/cox-neill.png")),
  card("Jonathan Woithe", "Ordinary Council Member (until 9-Sep-2026)\nSecretary (from 9-Sep-2026)", photo("../2026/assets/profile-pics/round/woithe-jonathan.png")),
  card("Russell Stuart", "Treasurer", photo("../2026/assets/profile-pics/round/stuart-russell.png")),
  card("Elena Williams", "Ordinary Council Member", photo("../2026/assets/profile-pics/round/williams-elena.png")),
  card("Harrison Oates", "Ordinary Council Member", photo("../2026/assets/profile-pics/round/oates-harrison.png")),
  card("Miles Goodhew", "Ordinary Council Member  (from 23-Sep-2026)", photo("../2026/assets/profile-pics/round/goodhew-miles.png")),

)
```





