# Contributing to Housing Tracker Availability Scanner

Thanks for helping improve this project. The scanner surfaces possible housing leads; it does not guarantee that a unit is vacant, affordable to a particular applicant, or eligible for ARCH/MFTE.

## Local setup

Use Python 3.10 or newer. From the repository root:

```bash
python -m venv .venv
```

Activate the environment and install the scanner dependencies:

```bash
python -m pip install -r requirements.txt
```

Run the offline unit tests:

```bash
python -m unittest discover -s tests -v
```

## Contribution expectations

- Prefer focused pull requests with a clear problem statement.
- Add deterministic tests for new parsing or classification behavior.
- Keep unit tests offline; do not make real network requests to property websites from tests.
- Use synthetic fixtures and never commit credentials, private information, or personal housing application records.
- Preserve source URLs, scan timestamps, and error information where applicable.
- Treat keyword matches and marketplace listings as leads, not verified availability.
- Keep program eligibility separate from vacancy detection. A property page mentioning affordability is not, by itself, proof of a qualifying ARCH/MFTE unit.
- Do not bypass logins, CAPTCHAs, rate limits, or access controls. Respect source-site terms and robots policies.
- Document parser limitations and avoid silently turning missing data into a positive eligibility or availability claim.

## Pull request checklist

- [ ] The change has a narrow, documented purpose.
- [ ] Relevant offline tests were added or updated.
- [ ] `python -m unittest discover -s tests -v` passes.
- [ ] No credentials or real applicant records are included.
- [ ] Output retains source URLs, timestamps, and uncertainty.
- [ ] Any network behavior respects site access restrictions and is clearly documented.
