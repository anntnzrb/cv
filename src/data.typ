// Data loading and composition for the localized CV configuration.

#let validate-language(lang, available-langs) = {
  if lang not in available-langs {
    panic({
      "❌ Language '"
      lang
      "' not supported. Available: "
      available-langs.join(", ")
      ". Please use a supported language or add it to i18n.yaml."
    })
  }
}

#let visible(items) = items.filter(item => {
  not item.at("hidden", default: false)
})

#let merge-localized(base-items, localized-items) = {
  base-items.map(item => item + localized-items.at(item.id, default: (:)))
}

#let localize-languages(base-languages, localized-languages) = {
  base-languages.map(lang => localized-languages.at(lang.id, default: lang.id))
}

#let contact-link(name, contact, prefix: "", display-key: none) = {
  if type(contact) == str {
    (name: name, link: prefix + contact, display: contact)
  } else if type(contact) == dictionary {
    (
      name: name,
      link: prefix + contact.url,
      display: contact.at(display-key, default: contact.url),
    )
  }
}

#let contact-links(contacts) = {
  let social-links = contacts
    .keys()
    .filter(key => key in ("website", "github", "linkedin"))
    .map(key => contact-link(
      key,
      contacts.at(key),
      display-key: "displayText",
    ))

  (
    contact-link("email", contacts.email, prefix: "mailto:"),
    ..social-links,
    ..if "address" in contacts {
      ((name: "location", display: contacts.address),)
    },
  ).filter(link => link != none)
}

#let load-config(lang) = {
  let i18n = yaml("/src/i18n.yaml")
  validate-language(lang, i18n.keys())

  let base-profile = yaml("/src/profile.yaml")
  let locale-content = yaml("/src/locales/" + lang + ".yaml")
  let contacts = base-profile.contacts + locale-content.contacts

  (
    i18n: i18n,
    locale: locale-content,
    contacts: contacts,
    links: contact-links(contacts),
    position: locale-content.position,
    tagline: locale-content.tagline,
    jobs: merge-localized(visible(base-profile.jobs), locale-content.jobs),
    education: merge-localized(
      base-profile.education,
      locale-content.education,
    ),
    skills: base-profile.skills,
    languages: localize-languages(
      base-profile.languages,
      locale-content.languages,
    ),
    awards: merge-localized(base-profile.awards, locale-content.awards),
    certifications: merge-localized(
      visible(base-profile.certifications),
      locale-content.certifications,
    ),
  )
}
