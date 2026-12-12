# Security Policy

## Supported Versions

| Version | Supported          |
|---------|--------------------|
| 0.1.x   | :white_check_mark: |

## Reporting a Vulnerability

If you discover a security vulnerability in deploykit, please report it responsibly:

1. **Do not** open a public GitHub issue
2. Email **mansianilpatil2425@gmail.com** with:
   - A description of the vulnerability
   - Steps to reproduce
   - Potential impact
3. You will receive a response within 48 hours

## Scope

deploykit scans repositories for security issues but does **not**:

- Execute any code from scanned repositories
- Send scanned code to external services
- Store or cache repository contents beyond the scan session
- Require write access to any repository

The web scanner at [deploykit.vercel.app](https://deploykit.vercel.app) fetches repository metadata via the public GitHub API only. No repository code is cloned or executed server-side.
