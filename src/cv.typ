#import "/templates/vantage/main.typ": setup-styles, vantage
#import "data.typ": load-config
#import "sections.typ": (
  build-awards, build-certifications, build-education, build-experience,
  build-languages, build-skills,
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
    #build-skills(config.skills, strings)
    #build-education(config.education, strings, config.locale)
    #build-awards(config.awards, strings)
    #build-languages(config.languages, strings)
    #build-certifications(config.certifications, strings)
  ],
)
