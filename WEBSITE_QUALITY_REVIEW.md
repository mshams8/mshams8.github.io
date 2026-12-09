# Portfolio quality review

Reviewed 9 December 2026 against the published portfolio and learning edition. This report covers the portfolio repository. The book and course have a separate repository and release review.

| Area | Status | Evidence |
| --- | --- | --- |
| Professional positioning and career | Tested | Homepage and professional experience identify engineering, research, teaching and leadership. Appointments and dates come from the approved academic CV, pages 1–2, and industry résumé, pages 1–2. The eight-month acting role has no inferred calendar dates. The Ain Shams appointment identifies approved leave and IESO as primary employer. |
| Research programs | Tested | Four dedicated programs present motivation, methods, evidence, software or teaching calculations, open questions and ways to collaborate. Each links to the research catalogue, book, course, experiment and film. |
| Speaking, recognition and service | Tested | The invited 2025 SmartGridComm workshop and panel, 2026 Calgary presentation, NERC contribution and ESIG report authorship are attributed in the public CV or résumé. The two 2026 awards link to their announcements. The ESIG award is identified as shared. |
| Publications | Tested with one resolver exception | All 39 catalogue titles matched the public academic CV after normalizing whitespace, case and punctuation. All 29 non-book DOI fields were checked with OpenAlex. Twenty-eight records returned matching titles (similarity above 0.93). DataCite confirmed the current book title and edition 1.13. The early-access LVRT article and its printed DOI appear on page 4 of the approved CV. DOI 10.35833/MPCE.2026.000612 returned HTTP 404 at doi.org, Crossref and OpenAlex. Its source link goes to IEEE Xplore record 11781214. The Xplore endpoint presented an access challenge to the automated check. No replacement DOI or publication date was inferred. |
| Knowledge Centre | Tested | One hub at `/learn/` links to the book, course, labs, research library, jurisdictional comparison, field cases and films, video library, Python and teaching data. Two original Markdown templates cover commissioning and connection recommendations. |
| Nine technical topics | Tested | Each includes an engineering decision, an original illustrative check, a limitation and links to a related publication, program, chapter, lesson, lab and film. The PERC page also links directly to the implementation documentation. |
| Production routing | Tested | Default build targets the published book 1.13 and course 2.2. A private build switch selects the coordinated future requirements, lab, capstone and model-comparison destinations. The private build does not assign a DOI or public URL to the new edition. |
| Search and accessibility | Tested | Search is case-insensitive and supports multiple words, keyboard input, cleared input and zero results. All 13 research and topic entries are navigable without JavaScript. Every HTML page has one H1, language, canonical URL, nonempty Open Graph fields and alternatives for images. Keyboard skip navigation reaches the main content. Automated checks are focused checks, not an accessibility certification. |
| Responsive and release checks | Tested | Chrome checked 20 routes at 390×844, 820×1180 and 1440×900 with no horizontal scrolling or uncaught JS errors. Screenshots of the desktop home, model topic, mobile hub and career page were inspected. The default build checked 60 HTML pages, 1,291 local references, 79 structured records, all bundled Python programs and 54 distinct external learning destinations including fragments. All these checks passed. |
| Indexing and sharing | Tested | The sitemap covers every canonical HTML page. The sitemap index includes the separately maintained book sitemap. Robots allows crawling. Publication metadata retains published, accepted, preprint, patent application or thesis status as recorded. The book and course keep distinct citation records and an edition-specific book DOI. Search-service indexing remains at the discretion of those services. |
| Privacy and rights | Tested within scope | Reviewed the new text and templates, all additions to the public build, the existing four PDF paths (three unique documents) and a path/contact/secret scan of 120 public text and PDF resources. New pages use original text and existing portfolio media only. No new employer documentation, restricted slides, proprietary system models, data releases or third-party diagrams were added. The existing CIGRE author copy has identical bytes at its two legacy URLs. Its historic reuse permission was not independently re-established here. Academic and résumé contacts are the existing public versions. The hub describes the educational scope, professional certification, authority for real connection decisions and personal views. |

## Reproduce

1. Run `python build_publications.py` and `python check_release.py --network`.
2. Run `python check_portfolio.py --chrome PATH_TO_CHROME` using Python Playwright and local Chromium or Chrome.
3. To check the coordinated release on an isolated worktree, run the generator and the portfolio check with `--next-learning`. Verify the four new destinations against the book candidate. Restore the default build before a standalone deployment.
4. Push only the approved default bundle for a standalone portfolio release. After deployment, probe the live home, knowledge centre, programs, topics, career, search and citations. Coordinate the separate major book and course release before enabling next-edition destinations.

## Source records

- [Approved academic CV](https://mshams8.github.io/downloads/Mohamed-Shamseldein-Academic-CV.pdf)
- [Approved industry résumé](https://mshams8.github.io/downloads/Mohamed-Shamseldein-Industry-Resume.pdf)
- [Energy Storage Canada award announcement](https://www.newswire.ca/news-releases/energy-storage-canada-recognizes-leadership-and-innovation-at-2026-awards-891861589.html)
- [ESIG shared award](https://www.esig.energy/2026-excellence-award-winners/)
- [Public book edition in DataCite](https://api.datacite.org/dois/10.5281/zenodo.24990934)
- [PERC1 model](https://www.powerworld.com/files/Power-Electronic-Reconnecting-and-Ceasing-PERC1-Load-Model.pdf) and [PERC2 implementation](https://www.powerworld.com/WebHelp/Content/TransientModels_HTML/Load%20Characteristic%20PERC2.htm)
