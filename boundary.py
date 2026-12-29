#!/usr/bin/env python3
"""Check a vulnerability report against a project's written security boundaries.

  boundary.py check  RULES.toml REPORT.md    does a stated rule possibly cover this report?
  boundary.py verify RULES.toml PROJECT_DIR  do the project's docs still say what the rules claim?

This is text matching, not judgement. A match is a reason to read the rule, never a
reason to close a report. Report text is only read, never run.
"""
import argparse
import re
import sys
import tomllib
from pathlib import Path

RULE_KEYS = {"id", "statement", "source", "quote", "ask", "all"}


def load_rules(path):
    with open(path, "rb") as f:
        config = tomllib.load(f)
    rules = config.get("rule", [])
    if not rules:
        raise ValueError("the rules file has no [[rule]] entries")
    for number, rule in enumerate(rules, 1):
        missing = RULE_KEYS - rule.keys()
        if missing:
            raise ValueError(f"rule {number} is missing: {', '.join(sorted(missing))}")
        if not rule["all"]:
            raise ValueError(f"rule {rule['id']}: 'all' must not be empty")
        for pattern in rule["all"]:
            re.compile(pattern)
    if len({r["id"] for r in rules}) != len(rules):
        raise ValueError("rule ids must be unique")
    for pattern in config.get("require", {}).values():
        re.compile(pattern)
    return config


def matches(config, text):
    """Rules whose every pattern occurs somewhere in the report."""
    return [r for r in config["rule"]
            if all(re.search(p, text, re.IGNORECASE) for p in r["all"])]


def missing_information(config, text):
    return [name for name, pattern in config.get("require", {}).items()
            if not re.search(pattern, text, re.IGNORECASE)]


def broken_rules(config, project):
    """Rules whose quoted sentence is no longer in the file they cite."""
    problems = []
    for rule in config["rule"]:
        path = Path(project) / rule["source"]
        if not path.is_file():
            problems.append((rule["id"], f"{rule['source']} does not exist"))
        elif " ".join(rule["quote"].split()) not in " ".join(
                path.read_text(encoding="utf-8").split()):
            problems.append((rule["id"], f"{rule['source']} no longer contains the quoted text"))
    return problems


def check(config, text):
    found, missing = matches(config, text), missing_information(config, text)
    for rule in found:
        print(f"POSSIBLY ALREADY ALLOWED  [{rule['id']}]")
        print(f"  Rule:   {rule['statement']}")
        print(f"  Source: {rule['source']}: \"{' '.join(rule['quote'].split())}\"")
        print(f"  Answer before submitting: {rule['ask']}")
    if missing:
        print(f"MISSING INFORMATION: {', '.join(missing)}")
    if not found:
        print("NO STATED RULE MATCHED. This does not mean the report is valid.")
    print("A person must make the final decision.")
    return 1 if found or missing else 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("check", "verify"))
    parser.add_argument("rules")
    parser.add_argument("target")
    args = parser.parse_args(argv)
    try:
        config = load_rules(args.rules)
        if args.command == "check":
            return check(config, Path(args.target).read_text(encoding="utf-8"))
        problems = broken_rules(config, args.target)
    except (OSError, ValueError, re.error) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    for rule_id, problem in problems:
        print(f"BROKEN  [{rule_id}] {problem}")
    print(f"{len(config['rule']) - len(problems)} of {len(config['rule'])} rules still backed by the docs.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
