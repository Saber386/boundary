# Security policy

Please report vulnerabilities privately with the "Report a vulnerability" button on this
repository's Security tab.

## Known limits

The rules file is trusted input. A slow regular expression in it can make the tool hang.

The result of a check is a hint, not a security decision.

Report text is not trusted. The tool must only read it. Anything in a report that makes the
tool run code or write files is a vulnerability.
