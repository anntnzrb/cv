#let theme = (
  primary: rgb("#3730a3"),
  link: rgb("#12348e"),
  icon-shift: (default: 1.5pt, contact: 2.5pt),
)

#let icon(name, shift: theme.icon-shift.default) = {
  box(baseline: shift, height: 10pt, image("/assets/icons/" + name + ".svg"))
  h(3pt)
}

#let find-me(services) = [
  #set text(size: 8pt)
  #(
    services
      .map(service => [
        #icon(service.name, shift: theme.icon-shift.contact)
        #if "display" in service {
          link(service.link)[#service.display]
        } else {
          link(service.link)
        }
      ])
      .join(h(10pt))
  )
]

#let term(period, location) = [
  #set text(size: 9pt)
  #icon("calendar") #period #h(1fr) #icon("location") #location
]

#let styled-link(dest, content) = [
  #set text(fill: theme.link, style: "italic")
  #link(dest, content)
]

#let setup-styles(body) = {
  set text(size: 9.8pt, font: "PT Sans")
  set page(margin: (x: 1.2cm, y: 1.2cm))

  show heading.where(level: 1): it => text(16pt, [#{ it.body } #v(1pt)])

  show heading.where(level: 2): it => text(fill: theme.primary, [
    #{ it.body }
    #v(-7pt)
    #line(length: 100%, stroke: 0.5pt + theme.primary)
  ])

  show heading.where(level: 3): it => text(it.body)

  show heading.where(level: 4): it => text(fill: theme.primary, it.body)

  body
}

#let two-column-layout(left-side, right-side) = grid(
  columns: (7fr, 4fr),
  column-gutter: 2em,
  left-side, right-side,
)

#let vantage(
  name: "",
  position: none,
  links: (),
  tagline: [],
  left-side,
  right-side,
) = {
  set document(title: name + "'s CV", author: name)

  [= #name]

  if position != none and position != "" {
    text(12pt, weight: "medium", [#position])
    v(0pt)
  }

  if links.len() > 0 {
    find-me(links)
  }

  v(6pt)
  tagline

  two-column-layout(left-side, right-side)
}

#let page-two(left-side, right-side) = {
  pagebreak()
  two-column-layout(left-side, right-side)
}
