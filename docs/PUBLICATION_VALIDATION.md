# Publication validation — 2026-10-28

Local Windows / Python 3.13.3 checks. Historical reports remain dated records; the full research matrix was not rerun.

| Check | Result |
| --- | --- |
| Six existing analytical modules | PASS: stage_4_validation, stage_5_validation, stage_6_validation, stage_10_validation, stage_11_validation, stage_12_validation. |
| Headless demo | PASS: 116 finite updates, normalized particle weights; trajectory.png and demo.json saved only under ignored demo_output/. |
| README numerical claims | PASS: tools/verify_selected_results.py independently reads four accepted comparisons, checks five paired seeds where applicable and absolute rounding tolerance 0.0000005 m. |
| Repository checker | PASS: Python AST, workflow JSON-compatible YAML, local path spelling, asset hashes and compact data hashes. |
| Scientific preservation | PASS: 96 existing source/historical-document SHA256 values match the earlier repository audit; 129 selected data files are checksummed. |
| Publication isolation | PASS: curated files copied into .publication-check/workspace; demo, README values and repository checker pass without omitted histories using an explicitly selected interpreter. |
| Credential heuristic | No matches for selected private-key, AWS key, GitHub token or assigned API-token patterns in selected text files. This is not an exhaustive secret audit. Historical account paths remain documented. |
| Whitespace | git diff --no-index --check against empty files used because no Git repository exists. Normal index diff unavailable. |

Executed with the isolated .publication-check/Scripts/python.exe:

```text
python -m pip install -r requirements.txt -c constraints-reference.txt
python -m pip check
python -B demo.py
python -B .github/scripts/check_repository.py
python -B tools/verify_selected_results.py
python -B -m experiments.stage_4_validation
python -B -m experiments.stage_5_validation
python -B -m experiments.stage_6_validation
python -B -m experiments.stage_10_validation
python -B -m experiments.stage_11_validation
python -B -m experiments.stage_12_validation
```

Installation detail: an unconstrained first install timed out downloading newer fonttools; a retry constrained fonttools=4.67.0 and tzdata=2026.5 to the working reference versions, installed successfully into the newly created environment, and passed pip check. The published targeted constraints also record the verified NumPy/Matplotlib/pandas/Pillow versions; the documented install then passed in that isolated environment. This is not a complete transitive lockfile. Original .venv was preserved.

Mermaid received static checks for flowchart header, balanced quotes and declared edge nodes. No Mermaid renderer was installed, so rendered layout/parser validation is not claimed. Desktop --show and Linux/macOS execution were not tested. Hosted GitHub Actions was not run and no success badge was added. CI versions were checked against the official [checkout](https://github.com/actions/checkout) and [setup-python](https://github.com/actions/setup-python) documentation on 2026-10-28; both document v7.

## Git delivery limitation

The supplied folder has no .git directory and git rev-parse / status / remote / branch commands report that it is not a repository. A Git user identity exists, but there is no existing branch, origin or index to preserve. The actual repository location/address was requested during preparation. No replacement history, guessed remote or branch was created. Therefore no staging, local commit hash, repository diff or valid origin/branch-derived push command can be supplied. Nothing was pushed or changed remotely.

No license exists and none was selected. Verified authorship/affiliation remain unspecified. [Publication selection](PUBLICATION_DATA.md) describes retained and excluded files; all original research files remain on disk.
