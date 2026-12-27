# Task: add one concept project, Basta, to rashstudio.in

You are working in the RASH Studio website repository. Manzil, Jal and Ukalo were added earlier from similar folders. Add Basta the same way, reusing exactly what was built for them. Everything you need is in `basta-kit/`.

First read how those projects are set up in the code, then show me a short plan. If Ukalo is not in the repository yet, tell me before you change anything.

## What is in the folder

- `public/`: copy its contents into the site's `public/`, keeping the paths: `work/basta/`, `concepts/basta/` and `og-basta.jpg`. If a path already exists, stop and tell me.
- `content/project.json`: one project, in the same shape as the others. Use the copy exactly as written.

**Basta must not appear on the landing page.** That page keeps the five projects it shows now. Basta lives in the Work section only.

## Do this

1. **Order:** on `/work`, put Basta straight after Ukalo. "Next project" then goes Ukalo, Basta, Zumlo.
2. **Landing page:** no change. `project.json` has `showOnHome: false`, handled the same way as Ukalo.
3. **Work page:** add its entry with `workCard` and `cover`.
4. **Case page `/work/basta`:** same template. All sections are `layout: "full"`. Use each image's own `width` and `height`. Use `hero.mobile` with its `media` query. The hero is bright orange, with space on the left on desktop and at the bottom on phones, so use the dark `hero.titleColor`. Check that the Back button and site header are readable on it at every width and in dark mode.
5. **Phone row:** four phones, centred when they all fit.
6. **"Open the live site":** a plain `<a>` to `/concepts/basta/`, new tab, `rel="noopener"`.
7. **SEO:** title, description and share image from `seo`, through the same per-page mechanism. Add `/work/basta` to the sitemap, not `/concepts/basta/`.
8. **Hosting:** `/concepts/basta/` must be served as files, like the other demos. Do not edit, lint, format or bundle anything inside it.

## Rules

- Do not redesign or refactor anything else. No new dependencies.
- No rounded cards, gradients, glows or new animations around the images.
- Show `disclaimer`. Never call this client work, and do not invent results, quotes or numbers.
- Do not commit or deploy until I say so.

## Check before you finish

Run the production build and preview it. At 390, 768 and 1440 px wide:
1. The landing page shows the same five projects as before, and Basta appears nowhere on it.
2. `/work` and `/work/basta` load directly and by navigation, with no console errors, missing images or sideways scroll.
3. `/concepts/basta/` plays from start to finish: type a name, turn and stamp the pencil, drag something into the tin, cover a book, add a missing item on the Check step, hold to pack, ring the bell. The bag leaves and the hook is empty.
4. The other projects look the same as before.
5. In the demo, choosing Class 1, Class 6 and Class 10 shows different things on the Tin and Books steps.

Tell me what you changed, file by file, and anything you could not test.
