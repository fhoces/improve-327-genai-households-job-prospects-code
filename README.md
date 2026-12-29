# Improvement of "Survey evidence on gen AI and households: job prospects amid trust concerns" (Aldasoro, Armantier, Doerr, Gambacorta and Oliviero)

BIS Bulletin 86, 23 April 2024. Its method is documented in BIS Working Paper 1197 by the same authors, on the same survey module.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the
bulletin and the working paper by the census project, for the chain behind the bulletin's main finding (the share of US household heads who
used generative AI tools in the past 12 months, with its 95 percent interval) and the four averages of its Graph 2.A on job prospects, with
tests on made-up files. Everything is in `improved/`. It holds none of the authors' materials and no input data. The code has never run on the
authors' data.

## Where to get the original materials

- **The bulletin**: https://www.bis.org/publ/bisbull86.htm (PDF: https://www.bis.org/publ/bisbull86.pdf). The authors published no code and
  no data for it. Section 2 of the report lists the places searched.
- **BIS Working Paper 1197, "The gen AI gender gap"** (summary statistics in its Table A1, the module's questionnaire in its appendix):
  https://www.bis.org/publications/working-paper-1197-gen-ai-gender-gap.pdf
- **Answers to the generative AI module of the February 2024 Survey of Consumer Expectations (SCE)**: held by the Federal Reserve Bank of New
  York, not posted.
- **SCE core public microdata 2020 to 2024** (survey weights, only for the weight switch; free):
  https://www.newyorkfed.org/medialibrary/interactives/sce/sce/downloads/data/frbny-sce-public-microdata-20-24.xlsx

## Running

Python 3 with pandas, numpy and scipy. From `improved/`:

    python3 test/test_all.py                          # made-up files and every test, a few seconds
    python3 code/run_all.py <folder with module.csv>  # the share, its interval, and the Graph 2.A averages

The layout of `module.csv` and `core.csv` is described at the top of `improved/code/genai_use.py`.
