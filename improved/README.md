# Survey evidence on gen AI and households (Aldasoro, Armantier, Doerr, Gambacorta and Oliviero, 2024): code written from the paper

The report on this improvement, with its checks and its limits, is [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

- `code/genai_use.py`: keeps the respondents who answered the use question, codes use in the past 12 months as 0 or 1, and computes the
  share with its 95 percent interval, the shares using gen AI at least monthly and at least weekly, and the four averages of Graph 2.A.
- `code/run_all.py`: runs it on a folder with `module.csv` (and `core.csv` when the weight switch is on); writes `out/results.json`.
- `code/settings.json`: every choice the papers leave open, with its place in the papers or the questionnaire.
- `test/make_fake.py`, `test/test_all.py`: made-up files with planted values and planted errors that must fail; results in `out/checks.txt`.
- `log/frozen.txt`: the note written before any run.
