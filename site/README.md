# NUL site
Static site, no build step on the host. Regenerate after editing `docs/` or `site/build.py`:
`pip install markdown && python3 site/build.py` (writes `site/public/`, which is committed).
Vercel: import the repo, framework "Other", leave build command empty; `vercel.json` sets the output directory to `site/public`.
