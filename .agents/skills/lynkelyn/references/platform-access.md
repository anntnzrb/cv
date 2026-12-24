# LinkedIn access routes

Checked on 2026-12-23. Open the source again before relying on a restriction, because access terms change.

| Route | What it can do | Who can use it |
| --- | --- | --- |
| [My Profile MCP server](https://learn.microsoft.com/en-us/linkedin/consumer/integrations/mcp/profile-agent/overview) | Read basic fields, experience, and projects. Add or update experience entries after the member approves a preview | Applications approved by LinkedIn |
| [LinkedIn Profile for Microsoft 365 Copilot](https://learn.microsoft.com/en-us/microsoft-365-app-certification/teams/linkedin-corporation-profile) | Same server, operated from Copilot | Copilot users. License requirements were not checked |
| [Profile Edit API](https://learn.microsoft.com/en-us/linkedin/shared/integrations/people/profile-edit-api) | Edit profile sections | Developers approved for the private `w_compliance` permission |
| [Self-serve permissions](https://learn.microsoft.com/en-us/linkedin/shared/authentication/getting-access) | Read name, headline, photo, and email. Post, comment, and like | Any developer |
| [Member Data Portability API](https://learn.microsoft.com/en-us/linkedin/dma/member-data-portability/member-data-portability-member/) | Export the member's own data. No editing | Offered under the EU Digital Markets Act. Eligibility outside the EU was not checked |
| [Unipile](https://developer.unipile.com/v2.0/docs/linkedin-edit-own-profile) | Edit the profile through a third-party API | Unipile customers. It is not a LinkedIn API |
| Browser control | What the signed-in user can do on the website | Prohibited for unauthorized agents by [LinkedIn policy](https://www.linkedin.com/help/linkedin/answer/a1341387) |

Prefer an official route when the user has access to one that covers the request. User approval of each action does not make browser control an authorized route.
