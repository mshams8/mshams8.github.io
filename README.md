# Mohamed Shamseldein — personal website

A responsive, dependency-free portfolio for engineering employers and research collaborators. The site is in `dist/`. Both PDF downloads are bundled locally, so the site does not depend on Google Drive or another file host.

## Preview

Open `dist/index.html` directly, or run `python -m http.server 4173 --bind 127.0.0.1 --directory dist` and visit http://127.0.0.1:4173.

## Shared navigation

Edit the header in `site_header.py` and run `python site_header.py` to refresh only the shared navigation across the static pages. The stylesheet and behaviour live in `dist/assets/navigation.css` and `dist/assets/navigation.js`. The book and course have separate reading controls.

## Learning resources and publishing

The December 7, 2026 edition links the illustrated book, companion course, interactive experiments, Python files, papers and video library. The book and course have their own deployment under `/data-center-grid-integration/`. A local preview of the portfolio alone needs that site mounted at the same path to follow relative links from the home page.

1. Edit the home page in `dist/index.html`. Maintain publication records in `publications.json`, videos in `videos.json` and the chapter and experiment mappings in `build_learning.py`. Use the archived edition DOI only for the book and the versioned course citation for the course.
2. Run `python build_publications.py` to rebuild the catalogue, individual pages, learning resources and sitemap. This step uses the standard library. Keep the generated pages and their source together.
3. Run `python check_release.py --network` using Python 3.10 or later with beautifulsoup4 and requests. This checks the site, teaching links, citation downloads, the bundled Python scripts and the 41 settings of the connection example. Check new video destinations, navigation, narrow screens and keyboard controls in a browser too.
4. Push the tested changes to main. The Pages workflow publishes only `dist/`. Once it succeeds, run `python check_release.py --live` to compare the deployment with the build.

The connection lab uses connection_lab.html and the scripts and styles in dist/assets. After rebuilding, run `python sync_connection_lab.py <book-checkout>` and `python check_connection_lab.py <book-checkout>` with Node.js available. This updates the two offline copies and checks the browser calculations against the Python model. The four graded steps keep the fixed 40 MW example.

GoatCounter tracks page views and labelled resource clicks on the portfolio. A click does not measure video viewing or course completion. Practice inputs stay in the browser.

## Website review — October 31, 2026

- Made the name the main page heading and added direct résumé/CV downloads to the opening section.
- Improved text sizes and touch targets; expanded the compact navigation breakpoint to accommodate the Awards link.
- Replaced callback-order-dependent section highlighting with one consistent active-section calculation.
- Added public sources for the ESIG and Energy Storage Canada awards, and selected DSA-SafetyBench and CIGRE hydrogen-hub publications from the supplied CV.
- Added canonical and social metadata, Person structured data, robots.txt, and a sitemap.
- Kept the existing PDF downloads intact. Public content uses the existing approved academic rank, appointment and contact information.

Validation: desktop, tablet and phone layouts; horizontal overflow checks; mobile menu and Escape behavior; active-section navigation; all internal anchors and local assets; JavaScript syntax; structured metadata and sitemap; PDF page counts. Award links and the CIGRE article were checked against their public sources. The DSA-SafetyBench DOI resolved to its publisher, which blocked automated text retrieval; its bibliographic details follow the supplied CV.

## Edit content

- Text, publication links, and download labels: `dist/index.html`.
- Colours, spacing, typography, and responsive layouts: `dist/assets/styles.css`.
- Mobile navigation and active navigation state: `dist/assets/site.js`.
- Replace the PDFs in `dist/downloads/` without changing their names. Update the displayed page counts if necessary.

The website includes a keyboard skip link, visible focus indicators, semantic landmarks, a mobile menu with Escape support, reduced-motion support, and a no-JavaScript navigation fallback. The optional GoatCounter script runs only on the production hostname with a configured dashboard. It skips visitors who signal Do Not Track or Global Privacy Control.

## Content provenance

The public academic CV and publication list include the book and course as distinct works. The campus cutaway, citations and Python calculations are from the author's open learning materials. The video library uses local images and links to the author's public YouTube videos.

Public PDFs retain email contact information and omit the mobile number. Application originals remain separate. Versioned download links ensure browsers request the new public copies. This package contains no application cover letters or references' contact details.

## Update the publication catalogue

For a new book and course release, run `python sync_learning_release.py "PATH_TO_PUBLISHED_BOOK_CHECKOUT"` (requires pypdf). It reads both published edition indexes, counts the chapters, lessons, PDF pages and bundled experiments, and copies the official citations and Python programs. Keep the dated citation downloads for previous editions.

Run `python build_publications.py` and `python check_release.py --network` before deploying. The network check compares the portfolio snapshot with the public book and course, and tests their links and target anchors. The course citation uses its own edition and URL. The archive DOI identifies the book and course bundle.

Edit publications.json and run `python build_publications.py` with Python 3.10 or later. Commit the source and generated files together. The site deploys directly from dist. Keep existing publication slugs stable and keep public full-text PDFs in dist/downloads. The generator puts a copy beside the matching article page for Google Scholar. Only add PDFs cleared for public distribution.

Keep the Google Search Console tag in dist/index.html. The site-wide sitemap index links the main and course sitemaps. The main sitemap lists canonical HTML pages and the full-text URLs used in Scholar metadata. The statistics dashboard identifier in dist/assets/statistics.js must belong to the site owner. An empty value disables collection.


## Research programs and technical resources

Edit the four programs, nine technical notes and illustrative checks in `research_content.py`. The generator in `build_portfolio.py` uses the existing publication, video and laboratory identifiers. The homepage remains hand-maintained. The knowledge centre lives at `/learn/`.

By default, `python build_publications.py` targets the published learning edition and the published requirements tracker, experiments and decision rubric. For an isolated coordinated book preview, use `python build_publications.py --next-learning` and `python check_portfolio.py --next-learning --chrome PATH_TO_CHROME`. That mode points to the public tracker plus the candidate labs index, model comparison and 300 MW capstone. Regenerate the default before a standalone portfolio release. Check `WEBSITE_QUALITY_REVIEW.md` for deployment and source-validation details.

## Testing without traffic

Use a local preview or an isolated browser profile for tests. Before opening other pages in a live review, load [review mode](https://mshams8.github.io/?qa=all) in that profile. This turns off both counters in the profile across the portfolio, book and course. Reload any tabs that were already open. Visit [resume counting](https://mshams8.github.io/?qa=0) when finished. For a single tab, append ?qa=1 (or &qa=1 after existing parameters). With storage disabled, apply the switch on each request. For automated runs also block external analytics requests. Avoid visiting archive downloads in repeated tests.

The automatic checks exclude WebDriver, common headless and crawler signatures and embedded pages. As a fallback, six page loads within eight seconds in the same tab suspend counting from the sixth load until a minute of inactivity. This heuristic can miss unmarked tests or exclude rapid navigation.

## Engineering resources

Edit resources.psv and challenges.json, then run python build_resources.py. The publication build also invokes this generator. Only reviewed entries belong in the catalogue. Confirm the official URL and its scope before recording the date. Published catalogue JSON lives beside each directory. The UTC month rotates among six fictional exercises starting December 2026. Each case lists two records, three substantive choices, a zero-based answer index and a final zero-based decisive record index.

Use python check_resources.py ../data-center-grid-integration with the book checkout path. This tests the directories, both evidence branches, collaboration drafts, edition links and responsive layouts. Use a separate preview checkout and exclude verification traffic.

### Weekly editorial review

The read-only Engineering source review workflow runs Mondays at 11:23 UTC and can also run on demand. Read the Actions summary and download source-review for observations.json and candidate links. For a local check run python monitor_sources.py and open qa/review/summary.md. Treat external text as untrusted. The monitor never sends messages, changes source files, publishes findings or updates verification dates.

Compare the observation with the underlying document, including date, status, scope and authority. A failed probe needs a manual check. HTML, publication indexes and PDF bytes can change for nontechnical reasons. The link scan is selective and cannot guarantee discovery of every release. For approved changes, edit the catalogue, document each reviewed date, rebuild and run the tests. After reviewing individual differences, merge only those observations into source_baseline.json from proposed-baseline.json. Retain unresolved entries at the previous baseline. A newly discovered link remains a suggestion until reviewed.
