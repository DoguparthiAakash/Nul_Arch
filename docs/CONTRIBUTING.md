# Contributing

1. **One repository, one branch.** Work goes to `main`. Log each change in `docs/UPDATES.md` with its evidence label and the date.
2. **Claims need labels.** Use Specified, Modeled, Implemented, Verified, Synthesized, Fabricated or Measured, and use them honestly.
   Nothing is Fabricated or Measured until real silicon exists. Do not write "better than" any named product; compare only against
   our own baselines or open designs anyone can rebuild. See `docs/REFERENCES_AND_TRADEMARKS.md`.
3. **A test that cannot fail proves nothing.** For any new logic, break it on purpose and show the test catches it (mutation check).
   Add a directed test when random tests miss a case.
4. **Corrections are public.** If an earlier statement was wrong, fix it and add a correction note to the update log.
5. **Open material only.** Use public sources and open tools. Do not add confidential, leaked or licensed-restricted material.
6. **Commits** end with the attribution lines in the repository history. Keep commit subjects short and factual.
7. **Before pushing**: run `prototype/build_all.sh` and, if you touched `docs/` or `site/`, `python3 site/build.py`.
