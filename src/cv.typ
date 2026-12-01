#import "/templates/vantage/main.typ": page-two, setup-styles, vantage
#import "data.typ": load-config
#import "sections.typ": (
  build-certifications, build-experience, build-references, build-sidebar,
)

#let lang = sys.inputs.at("lang", default: "en")
#let config = load-config(lang)
#let strings = config.i18n.at(lang)

#set text(lang: lang)
#show: setup-styles

#vantage(
  name: config.contacts.name,
  position: config.position,
  links: config.links,
  tagline: config.tagline,
  [
    #build-experience(config.jobs, strings)
  ],
  build-sidebar(config, strings, config.locale),
)

#page-two(
  build-certifications(config.certifications, strings),
  build-references(config.references, strings),
)
