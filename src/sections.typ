#import "/templates/vantage/main.typ": icon, styled-link, term

#let optional-section(config, field, title, render) = {
  let items = config.at(field, default: ())
  if items.len() == 0 { return }

  heading(level: 2)[#title]
  render(items)
  [ \ ]
}

#let bullet-list-section(config, field, title, vertical: false) = {
  let items = config.at(field, default: ())
  if items.len() == 0 { return }

  heading(level: 2)[#title]
  if vertical {
    items.map(item => [• #item]).join([ \ ])
  } else {
    items.chunks(4).map(row => row.map(item => [• #item]).join([ ])).join([ \ ])
  }
}

#let content-separator() = (
  v(-0.5em)
    + align(center)[#line(length: 3cm, stroke: 0.5pt + gray)]
    + v(-0.5em)
)

#let product-name(product) = {
  if product.at("link", default: "") != "" {
    styled-link(product.link)[#product.name]
  } else {
    product.name
  }
}

#let employer-line(job) = [
  #if "product" in job [
    _#link(job.company.link)[#job.company.name] - #product-name(job.product)_ \
  ] else [
    _#link(job.company.link)[#job.company.name]_ \
  ]
]

#let job-location(job, strings) = [
  #job.location#if job.at("hybrid", default: false) [ (#strings.hybrid)]
]

#let build-job-entry(job, strings) = [
  #let job-end = if job.to == "present" { strings.present } else { job.to }
  === #job.position \
  #employer-line(job)
  #term[#job.from --- #job-end][#job-location(job, strings)]

  #job.description.map(point => [- #par(justify: true)[#point]]).join()
]

#let build-edu-entry(edu, locale-content) = [
  === #if edu.place.at("link", default: "") != "" {
    link(edu.place.link)[#edu.place.name]
  } else {
    edu.place.name
  } \
  #h(0.5em) #icon("calendar") #edu.from - #edu.to \
  #h(0.5em) #icon("location") #edu.location \
  #if edu.at("major", default: "") != "" {
    [#h(0.5em) #icon(
        "graduation-cap",
      ) #edu.degree #locale-content.education.preposition #linebreak() #h(
        0.5em,
      ) #h(1.6em) #edu.major]
  } else {
    [#h(0.5em) #icon("graduation-cap") #edu.degree]
  } \
]

#let build-experience(jobs, strings) = {
  if jobs.len() == 0 { return }

  [== #strings.experience]
  jobs.map(job => build-job-entry(job, strings)).join(content-separator())
}

#let format-cert-date(date-str, months) = {
  let (year, month-num) = date-str.split("/")
  months.at(int(month-num) - 1) + ", " + year
}

#let cert-detail-parts(cert, strings) = (
  ..if cert.at("date", default: "") != "" {
    (format-cert-date(cert.date, strings.months),)
  },
  ..if "hours" in cert {
    (str(cert.hours) + "h",)
  },
)

#let render-cert-entry(cert, strings) = [
  #let detail-parts = cert-detail-parts(cert, strings)
  #let detail = if detail-parts.len() > 0 {
    "(" + detail-parts.join(", ") + ")"
  } else {
    ""
  }
  === ★ #cert.name \
  #h(0.5em)_#cert.issuer#if detail != "" { " " + detail }_ \
]

#let build-certifications(certifications, strings) = {
  if certifications.len() == 0 { return }

  [== #strings.certifications]
  certifications.map(cert => render-cert-entry(cert, strings)).join()
}

#let render-reference(ref) = [
  *#ref.name* - #emph[#ref.title] \
  #ref.description \
  #icon("email")#link("mailto:" + ref.email)[#raw(ref.email)]#if (
    "phone" in ref
  ) [ | #ref.phone] \
]

#let build-references(refs, strings) = {
  if refs.len() == 0 { return }

  [== #strings.references]
  refs.map(render-reference).join(content-separator())
}

#let build-sidebar(config, strings, locale-content) = [
  #let education = (
    config
      .education
      .map(edu => build-edu-entry(edu, locale-content))
      .join(content-separator())
  )

  == #strings.education
  #education

  #bullet-list-section(config, "skills", strings.skills)

  #bullet-list-section(config, "technologies", strings.technologies)

  #bullet-list-section(config, "methodology", strings.methodology)

  #bullet-list-section(config, "languages", strings.languages, vertical: true)

  #optional-section(
    config,
    "achievements",
    strings.achievements,
    achievements => achievements
      .map(achievement => [
        === #achievement.name \
        #achievement.description
      ])
      .join(),
  )
]
