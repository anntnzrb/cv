#import "/templates/vantage/main.typ": icon, space, styled-link, term

#let product-name(product) = {
  if product.at("link", default: "") != "" {
    styled-link(product.link)[#product.name]
  } else {
    product.name
  }
}

#let employer-line(job) = emph({
  link(job.company.link, job.company.name)
  if "product" in job {
    " - " + product-name(job.product)
  }
})

#let job-location(job, strings) = [
  #job.location#if job.at("hybrid", default: false) [ (#strings.hybrid)]
]

// Draws the line only when the jobs around it are on the same page. The block keeps
// its size either way, so the layout stays stable.
#let content-separator() = block(
  above: space.group,
  below: space.group,
  width: 100%,
  height: 0.5pt,
  context {
    let previous = query(selector(<job>).before(here())).last()
    let next = query(selector(<job>).after(here())).first()
    if previous.location().page() == next.location().page() {
      align(center, line(length: 3cm, stroke: 0.5pt + gray))
    }
  },
)

// A section that never splits across pages. The outer block sets the space above,
// because Typst drops the heading's own space at the start of a container.
#let unbroken-section(body) = block(
  breakable: false,
  above: space.section,
  body,
)

// Keeps an entry on one page and its lines evenly spaced.
#let entry(..lines) = block(
  breakable: false,
  above: space.group,
  below: space.entry,
  stack(spacing: space.line, ..lines),
)

#let build-job-entry(job, strings) = {
  let job-end = if job.to == "present" { strings.present } else { job.to }
  entry(
    [#metadata(none)<job>
      === #job.position],
    employer-line(job),
    term([#job.from --- #job-end], job-location(job, strings)),
    v(2pt) + list(..job.description),
  )
}

#let build-edu-entry(edu, locale-content) = {
  let place = edu.place
  let major = edu.at("major", default: "")
  let period = if edu.from == edu.to [#edu.from] else [#edu.from --- #edu.to]
  entry(
    [=== #if place.at("link", default: "") != "" {
      link(place.link)[#place.name]
    } else {
      place.name
    }],
    emph[#edu.degree#if (
        major != ""
      ) [ #locale-content.education.preposition #major]],
    ..if edu.at("track", default: "") != "" { (edu.track,) },
    term(period, edu.location),
  )
}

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
  - *#cert.name* --- _#cert.issuer#if detail != "" { " " + detail }_
]

#let build-awards(awards, strings) = unbroken-section[
  == #strings.awards
  #awards.map(award => render-cert-entry(award, strings)).join()
]

#let build-certifications(certifications, strings) = {
  if certifications.len() == 0 { return }

  [== #strings.certifications]
  certifications.rev().map(cert => render-cert-entry(cert, strings)).join()
}

#let build-education(education, strings, locale-content) = unbroken-section[
  == #strings.education
  #education.map(edu => build-edu-entry(edu, locale-content)).join()
]

#let build-skills(groups, strings) = unbroken-section[
  == #strings.skills
  #list(
    marker: none,
    body-indent: 0pt,
    ..groups.map(
      group => [*#strings.skill_groups.at(group.id):* #group.items.join(", ")],
    ),
  )
]

#let build-languages(languages, strings) = {
  [== #strings.languages]
  languages.join(", ")
}
