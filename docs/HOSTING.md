# Putting Filtration online

Filtration has no server code. The published version is a folder of static files, 3.2 MB. Python comes from the public jsDelivr CDN when a visitor first runs a cell. Any static host will do.

## Comparison

| Service | Fits | Does not fit | Verdict |
|---|---|---|---|
| **GitHub Pages** | Free for public repositories. Source, history and site in one place. The workflow in this project tests and publishes on every push | Custom HTTP headers are not possible, so the content security policy in `_headers` is ignored. Free use needs a public repository | **Recommended** |
| **Cloudflare Pages** | Reads `_headers`. Accepts a folder by drag and drop, without Git | One more account | Best alternative, and the one for a private repository |
| Netlify | Also reads `_headers` and accepts a dropped folder | Usage limits on the free plan | Works |
| Vercel | Fast, connects to GitHub | Built for applications with server code. Its free plan is for non-commercial use | Works, no advantage here |
| A server of your own | Full control | Maintenance and cost without benefit, since nothing runs on it | Not advised |

Plans and limits change. Check the page of the service before you rely on one. This comparison is from general knowledge of the services, not from a test on each.

## GitHub Pages, step by step

1. On github.com choose *New repository*. Name `filtration`, public, without README, licence or `.gitignore`.
2. In this folder run `python tools/export_repo.py`. It writes `dist/repository` without restricted data, your work or the old git history. (The file `filtration-repository.zip` is the same folder, ready made.)
3. Push that folder:

   ```
   cd dist/repository
   git init -b main
   git add .
   git commit -m "Filtration"
   git remote add origin https://github.com/YOUR-NAME/filtration.git
   git push -u origin main
   ```

   Without the command line: GitHub Desktop, *Add local repository*, *Publish*. The upload page of github.com is not suitable, because it takes at most 100 files at a time.
4. In the repository open *Settings*, *Pages*, and set *Source* to **GitHub Actions**.
5. Open *Actions*, choose *Publish*, *Run workflow*. After some minutes the site is at `https://YOUR-NAME.github.io/filtration/`.
6. Verify the real site: `python tests/public.py --url https://YOUR-NAME.github.io/filtration/`. The test opens every page, runs Python from the CDN and tries the site without a connection. Until it passes, treat the site as unverified.

For later changes run step 2 again. It keeps the `.git` folder, so `git add . && git commit && git push` publishes the update.

## Cloudflare Pages without Git

1. Unpack `filtration-website.zip`, or run `python tools/build_public.py`, which writes `dist/public`.
2. In the Cloudflare dashboard open *Workers & Pages*, create a Pages project by direct upload, name it, and drop the folder.
3. Verify with `python tests/public.py --url https://NAME.pages.dev/`.

## What differs online

- **Four datasets are missing**: S&P 500 and VIX, eight stocks, Treasury par yields, and SPY options. The laboratories use open data and say so. Python explains what is missing. To use the full data yourself, export the *data pack* in your desktop copy and import it on the *Data* page online. It stays in your browser and is not uploaded.
- **Work is saved in the browser only.** Export backups. A visitor's work is on the visitor's device. The site has no accounts, no cookies and no tracking.
- **It works without a connection** after the first visit. Python does too, for packages you have used once.
- **No secrets exist in the project.** The app calls no paid interface. `build_public.py` and `export_repo.py` stop if they find restricted data or anything like a key. If you ever add a service that needs a key, do not put it in these files: every visitor can read them.

## Environment variables

None are needed online. For the desktop version `FILTRATION_USERDATA` moves the folder for your work, for example into a synchronised folder: `FILTRATION_USERDATA=~/Documents/filtration python3 serve.py`. This works with `serve.py`, not with the PowerShell server.
