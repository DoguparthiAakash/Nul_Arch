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

## Ways to contribute
| You have | Do this |
|---|---|
| A paper, dataset, device model or lab contact | Open a **Research contribution** issue. Public sources only |
| An idea for the architecture or ISA | Open an **Architecture proposal** issue with a way to test it |
| Verilog or verification skills | Pick an item from the roadmap, write a test first, open a pull request |
| Analog or device-modeling skills | Help with the regulator and the carbon-silicon modeling track (`docs/research/`) |
| Docs or design skills | Fix or extend a page in `docs/`, rebuild the site, open a pull request |
| A wrong claim or failing test | Open a **Bug or incorrect claim** issue |
| Time, equipment or contacts | Open an **Offer help** issue |
Issues: https://github.com/DoguparthiAakash/Nul_Arch/issues/new/choose
