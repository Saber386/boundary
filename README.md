# boundary (prototype)

Many vulnerability reports describe real behaviour that a project already documents as
allowed. `boundary` lets a project write those limits down once, so a reporter can check
a report before sending it.

    git clone https://github.com/Saber386/boundary
    cd boundary
    python3 boundary.py check  examples/curl.toml examples/report.md
    python3 boundary.py verify examples/curl.toml path/to/curl

- `check` lists stated rules that may cover the report, quotes the documentation, and asks
  the question the reporter should answer. It also lists missing information.
- `verify` is for CI. It fails when a quoted sentence is no longer in the project's docs.
  It checks documentation only. It does not notice code that breaks a rule.

More: [writing rules](docs/rules.md), [running it in CI](docs/ci.md),
[contributing](CONTRIBUTING.md).

Python 3.11 or newer, no dependencies. Exit codes: 0 nothing found, 1 something found, 2 error.

## It must not be used to close reports

It is text matching. In the first test it flagged 2 of 40 reports that curl had accepted
as real vulnerabilities. A person has to decide every time.

## First test

Five example rules, tested on 100 public curl reports submitted May to October 2026.

| Reports | Flagged |
|---|---|
| Accepted by curl (HackerOne status "resolved") | 2 of 40, all wrong |
| Rejected by curl | 17 of 60 |

Of those 17, an AI's reading of the reports called 12 clearly covered by a curl rule, 1
possibly covered and 4 not covered.

- Those readings are **AI estimates**, made without the maintainers' comments. No person
  has labelled the reports.
- The rejected reports had been read before the rules were written, so 17 of 60 is
  flattering. The accepted reports had not been read.
- One project and five rules. The curl rules are unofficial and not endorsed by curl.
- `evaluate.py` produced these numbers, but the dataset it reads is not published yet, so
  nobody else can repeat the test today.

## Status

An early prototype, built and tested with AI help, to find out whether maintainers want
this. MIT licensed.
