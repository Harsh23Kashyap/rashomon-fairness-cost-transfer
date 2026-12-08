# Paper selection

Checked 2026-12-05. Speed-first rule: at most 2 candidates, take the first that passes the feasibility gate. Candidate 1 passed, so candidate 2 was not assessed in depth. No paper was named or offered by the professor.

Gate for this package: CPU-only Apple laptop, free tools, pip-installable code, public data, primary experiment plus its clean rerun under about 30 minutes at a scale where the effect still shows.

## Candidate 1: Be Intentional About Fairness!: Fairness, Size, and Multiplicity in the Rashomon Set

- Venue and year: EAAMO 2025 (Best Paper Honorable Mention per her publications page); arXiv 2501.15634v1, January 2025, 34 pages.
- Authors: Gordon Dai, Pavan Ravishankar, Rachel Yuan, Daniel B. Neill, Emily Black. Emily Black is last author and co-senior author with Daniel B. Neill (footnote: "Co-senior authors (equal contribution)").
- Authorship verified: the arXiv source lists her affiliations as Center for Data Science, NYU, and Department of Computer Science and Engineering, Tandon School of Engineering, NYU, which match the official faculty page. The paper is listed on https://emblack.github.io/publications/.
- Open access: https://arxiv.org/abs/2501.15634 (CC BY 4.0 per the arXiv abstract page).
- Code: no released code. The paper gives no repository link, and a GitHub repository search for the title and for "rashomon fairness size multiplicity" returned 0 results. The method is fully specified (Algorithm 1 knapsack for PPR, Algorithm 3 Gibbs sampler, Section 4.3.1 logistic baseline), so it can be reimplemented with numpy and scikit-learn from pip. No third-party code is copied.
- Data: German Credit (UCI Statlog, CC BY 4.0) and Adult (UCI, CC BY 4.0), both public. The paper used a Kaggle preprocessed German file; we would derive the same fields from the UCI original. The third dataset, Heritage Health, needs a feature-generation SQL script and the original competition data; it is left out.
- Feasibility gate: PASS.
  - Authorship: pass (last author, co-senior).
  - Access: pass (arXiv, CC BY 4.0).
  - Artifact: no code released; reimplementation from the paper's pseudocode, labelled as such.
  - Data: pass for German and Adult; Health excluded.
  - Compute fit: pass. The fairest-model search is O(N log N) after 5-fold logistic regression. The Gibbs sampler is O(N) per sweep; the paper uses 10,000 sweeps. German (N = 1,000) at full sweeps is about 10 million single-element updates, minutes in numpy-backed Python. Adult (N = 46,443) at full sweeps is about 464 million updates, too slow in plain Python, so Adult runs with fewer sweeps or a vectorised sweep.
  - Scale: the main effect (optimal PPR disparity falls to 0 by epsilon 0.004 on German, while uniform samples stay near 0.11 to 0.14) shows at N = 1,000, so the full German experiment is the primary target; Adult at reduced sweeps is secondary.
- Substance scores: scientific value 24/30, centrality 23/25 (model multiplicity and less discriminatory algorithms are her core line), headroom 15/20 (the paper's own open question is how far reachable model classes fall short of the largest possible set), scale invariance 13/15, application and fit 8/10. Total 83/100.

## Candidate 2: D-hacking

- Venue and year: ACM FAccT 2024. Authors: Emily Black, Talia Gillis, Zara Yasmine Hall (first author).
- Open access: https://facctconference.org/static/papers24/facct24-43.pdf
- Not assessed: candidate 1 passed the gate first. Code, data licenses and compute were not checked, and no scores are given.

## Chosen paper

Chosen paper: Be Intentional About Fairness!: Fairness, Size, and Multiplicity in the Rashomon Set (arXiv 2501.15634v1).

Why it won: it passed the gate first. It is a tabular multiplicity experiment on German Credit and Adult with scikit-learn and cheap algorithms, and it sits at the centre of her less-discriminatory-algorithms work. Its weakness for reproduction is the lack of released code, so every number we produce comes from our own reimplementation.


