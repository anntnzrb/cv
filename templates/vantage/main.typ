#let theme = (
  primary: rgb("#3730a3"),
  link: rgb("#12348e"),
  icon-shift: (default: 1.5pt, contact: 2.5pt),
)

#let icon(name, shift: theme.icon-shift.default) = {
  // Icons are decorative, so assistive technology and text extraction skip them.
  pdf.artifact(box(baseline: shift, height: 10pt, image(
    "/assets/icons/" + name + ".svg",
  )))
  h(3pt)
}

#let find-me(services) = [
  #set text(size: 10pt)
  #(
    services
      .map(service => [
        #icon(service.name, shift: theme.icon-shift.contact)
        #if "link" in service {
          link(service.link)[#service.display]
        } else {
          service.display
        }
      ])
      .join(h(10pt))
  )
]

#let term(period, location) = [
  #set text(size: 10pt)
  #icon("calendar") #period #h(1fr) #icon("location") #location
]

#let styled-link(dest, content) = [
  #set text(fill: theme.link, style: "italic")
  #link(dest, content)
]

// Vertical rhythm, from tightest to loosest: lines < bullets < entries < sections.
#let space = (line: 0.6em, group: 0.75em, entry: 1.25em, section: 1.7em)

#let setup-styles(body) = {
  set page(paper: "a4", margin: 1.9cm)
  set text(size: 10.5pt, font: "Source Sans 3", hyphenate: false)
  set par(
    leading: space.line,
    spacing: space.group,
    justify: false,
    linebreaks: "optimized",
  )
  set list(indent: 0pt, body-indent: 0.6em, spacing: space.line)

  show heading.where(level: 1): set text(size: 20pt)
  show heading.where(level: 1): set block(above: 0pt, below: 12pt)

  show heading.where(level: 2): it => block(
    above: space.section,
    below: space.group,
    width: 100%,
    sticky: true,
    stroke: (bottom: 0.5pt + theme.primary),
    inset: (bottom: 4pt),
    text(size: 12.5pt, fill: theme.primary, it.body),
  )

  show heading.where(level: 3): set text(size: 10.5pt)
  show heading.where(level: 3): set block(
    above: 0pt,
    below: space.line,
    sticky: true,
  )

  body
}

#let vantage(
  name: "",
  position: none,
  links: (),
  tagline: [],
  body,
) = {
  set document(title: name + " - CV", author: name)

  [= #name]

  if position != none and position != "" {
    block(above: 0pt, below: 12pt, text(size: 12pt, position))
  }

  if links.len() > 0 {
    block(above: 0pt, below: 14pt, find-me(links))
  }

  block(above: 0pt, below: space.section, tagline)

  body
}
