# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | :white_check_mark: |

## Reporting a Vulnerability

If you discover a security vulnerability, please do NOT open a public issue.
Instead, report it privately to the project maintainers.

### What to Include

- Description of the vulnerability
- Steps to reproduce
- Affected component(s) and version(s)
- Potential impact
- Suggested fix (if available)

### Scope

This project is a Claude Code skill harness that orchestrates analysis of
virtual-item market data. Security considerations include:

- **API key exposure**: No API keys are hardcoded. Use environment variables.
- **Data fetching**: External requests go to known academic APIs (ArXiv, Semantic Scholar) and RSS feeds.
- **File operations**: The knowledge updater writes to `SECOND-KNOWLEDGE-BRAIN.md` only.
- **Dependency safety**: Dependencies are version-pinned; run `pip-audit` regularly.

### Response Timeline

- Acknowledgment: within 48 hours
- Initial assessment: within 5 business days
- Fix release: depends on severity

## Best Practices for Users

- Run the knowledge updater in a sandboxed environment
- Review crawled content before appending to the knowledge base
- Keep Python dependencies up to date with `pip install --upgrade -r requirements.txt`


---

📡 free trading signals — daily picks → [https://194-242-56-10.sslip.io/m/gh](https://194-242-56-10.sslip.io/m/gh)
