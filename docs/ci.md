# Checking rules in CI

`verify` fails when a sentence quoted by a rule is no longer in your docs. This step for
GitHub Actions assumes the rules are in `boundary.toml` at the top of your project:

```yaml
- uses: actions/checkout@v4
- uses: actions/setup-python@v5
  with:
    python-version: "3.13"
- run: pip install git+https://github.com/Saber386/boundary
- run: boundary verify boundary.toml .
```

For anything important, pin the install to a commit by adding `@<commit>` to the address.

`verify` reads documentation only. It does not notice code that breaks a rule.
Do not use `check` to close reports automatically. It has flagged real vulnerabilities.
