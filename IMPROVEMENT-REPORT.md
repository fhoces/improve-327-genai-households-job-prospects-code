# Improvement report: Survey evidence on gen AI and households

| | |
|---|---|
| Study | Survey evidence on gen AI and households: job prospects amid trust concerns |
| Authors | Iñaki Aldasoro, Olivier Armantier, Sebastian Doerr, Leonardo Gambacorta and Tommaso Oliviero, 2024 |
| Version used | BIS Bulletin 86, 23 April 2024, https://www.bis.org/publ/bisbull86.htm, read with BIS Working Paper 1197 by the same authors on the same survey module |
| Census score before | 2 of 6: method described in detail; no code or data published |
| Census score after | 3 of 6: code written from the paper, tested on made-up files; mark "our code, never run on the authors' data" |
| Date | 28 December 2026 |
| Done by | Claude Opus 5.5, under the census project's improvement protocol |
| Cost | 3.59 dollars at API list prices: 1.64 for the searches, the code and its checks and 1.95 for the second check and this repository |

## 1. Summary
The bulletin's main finding, that almost half of US household heads used gen AI tools in the past 12 months (43.7 percent in Table A1 of Working Paper 1197), comes from a survey module whose answers are not public, and no code was published. This repository adds code written from the bulletin and the module's questionnaire that computes that share, its 95 percent interval, the monthly and weekly shares, and the four averages of the bulletin's job prospects chart (Graph 2.A). The code was tested only on made-up files shaped like the module, so the score rises to 3 and the number itself was not reproduced.

## 2. What the authors published
The bulletin and Working Paper 1197, with the module's full questionnaire in the working paper's appendix. No code and no data. Searched on 28 December 2026: GitHub repositories (two searches, no result), DataCite (no candidate), one web search on the module. The New York Fed posts public microdata of the core survey and of several other modules, not of this module (checked the same day for an earlier improvement on the same module). A New York Fed blog post of October 2024 on questions added to the same February 2024 survey prints a different share (31 percent of its sample had used a gen AI tool) and links no data.

## 3. What was improved
`improved/code/` holds the computation. It reads the module file, keeps the respondents who answered the use question, builds the use dummy as the bulletin defines it (0 for "Never", 1 for any other answer), and returns the share with its 95 percent interval. The same run returns the shares using gen AI at least monthly and at least weekly, and the averages of the four 0 to 100 questions on chances of higher productivity, new job opportunities, job loss and a lower salary.
Every choice the papers leave open is a named switch in `improved/code/settings.json`, with the place in the papers.
The code starts from the census project's earlier improvement of Working Paper 1197 on the same module (github.com/fhoces/improve-3551-genai-gender-gap-code).

## 4. How it was checked
`improved/test/make_fake.py` writes three made-up module files (different seeds and planted counts) with 1,024 rows, 890 completers, some who answered only the first question and quit, and the job questions blank for respondents not working. On each, the code returns exactly the shares, counts, standard deviations, intervals and averages the generator planted (to 12 digits). Six planted errors must change the result, and all did: non-completers kept as non-users, the use dummy set to monthly use or more, a survey weight applied, respondents who quit after the first question kept, blank job answers counted as zero, and the new-job question averaged over workers only. A run from a clean copy gave the same files. Two checks on printed values: the standard deviations printed in Table A1 of Working Paper 1197 (.496 and .361) fit a 0/1 share of .437 and .154 on 890 respondents. No made-up file is set to a number the authors printed. A second check by a new agent wrote its own version of the steps from the papers, got the same numbers on the made-up files, and planted two more errors (a filter on the wrong question, and respondents dropped when a job question is blank); the checks caught both.

## 5. What it does not do
It does not reproduce 43.7 percent or any other number of the bulletin: the module's answers are not public. Made-up files never count as a result. It does not compute the group shares (by gender, education, age and income) or the trust and privacy charts.

## 6. Choices the paper does not state
- Coding of the use answers in the data file: assumed 1 to 5 in the printed order.
- Which respondents count: those who answered the use question (890 in Working Paper 1197). The bulletin reports 893 respondents and does not say why. Option: everyone who started the module.
- Survey weights: none (neither document mentions weights). Option: the core survey weight of February 2024.
- The 95 percent interval: the usual interval of a mean with the t distribution. Options: normal, Wilson.
- The job prospects questions were asked only of respondents working (or, for new job opportunities, working or looking for work). Default: average over the respondents who answered. The bulletin's averages (27 to 30 percent and 13 percent) are higher than those of Working Paper 1197 Table A1 (22.8, 20.7, 9.8 and 9.3 on 890 respondents), which fits blank answers counted as zero in the working paper and left out in the bulletin. This is a note from printed numbers only; it carries no level. Option: blanks as zero.
Details: `improved/out/choices.tsv`.

## 7. How to get the data
The answers to the gen AI module of the February 2024 Survey of Consumer Expectations are held by the Federal Reserve Bank of New York and are not posted. The core survey's public microdata, with the weights, are on the New York Fed's site. The repository holds no data.

## 8. How to run it
Python 3.11 with pandas 2.2, numpy 1.26 and scipy 1.13. From the folder `improved/`:
`python3 test/test_all.py` makes the three made-up files if they are missing, runs every check and writes `out/checks.txt`.
`python3 code/run_all.py <folder with module.csv>` runs the computation (add `core.csv` with the weights when the weight switch is on).

## 9. Files
`improved/code/`: the computation, its settings and the one command. `improved/test/`: the made-up file generator and the checks. `improved/out/`: checks, choices and the result on one made-up file. `improved/log/frozen.txt`: the note written before any run. `improved/inputs/SOURCES.tsv`: the two documents read, with their addresses.
