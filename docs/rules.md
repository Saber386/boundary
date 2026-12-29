# Writing rules

Rules live in one TOML file. Each `[[rule]]` states one limit your project already documents.

| Key | Meaning |
|---|---|
| `id` | Short unique name |
| `statement` | The limit in one plain sentence |
| `source` | The file in your project that documents it |
| `quote` | The exact sentence from that file. Line breaks and extra spaces do not matter |
| `ask` | What a reporter must answer to show their report is still valid |
| `all` | Regular expressions. Every one must match somewhere in the report. Case is ignored |

The optional `[require]` table names information every report needs, each with a regular
expression that finds it.

## Advice

- Write the documentation first. If you cannot quote a sentence, it is not a stated limit.
- Make `ask` a question with a real "yes, it is still a problem" answer.
- Prefer several narrow patterns. A broad rule will match real vulnerabilities.
- Test a rule on reports you accepted, not only on ones you rejected.

See [examples/curl.toml](../examples/curl.toml) for five rules.
