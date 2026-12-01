# Password Strength Checker

A local Streamlit application for password education, strength estimation and secure password generation. This earlier project extends the portfolio's foundational command-line Password Security Auditor with a graphical interface and third-party libraries.

[Back to learning section](../../README.md) · [Portfolio home](../../../README.md) · [Architecture diagram](../../../architecture-diagrams/README.md#password-strength-checker)

## Features

- Estimate the strength of a sample password with `zxcvbn`.
- Display educational feedback and estimated strength.
- Optionally check for a known breach using the Have I Been Pwned password range service.
- Generate random passwords using Python's `secrets` module.
- Provide an interactive Streamlit interface.

## Requirements

Python 3 and the packages in [requirements.txt](requirements.txt).

## Getting started

```bash
git clone https://github.com/DominikMedecki/Python.git
cd Python/04-python-file-handling-and-networking/projects/02-password-strength-checker
python -m venv .venv
```

Activate the virtual environment on your platform, then run:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Limitations

Use the application locally with fictional demonstration passwords. Strength estimates are approximate. The optional breach lookup requires internet access and sends a hash prefix to the external service. No live breach lookup was performed during migration.

## Migration notes

The original Streamlit project was brought into the Python portfolio. The password generator now uses a cryptographically secure randomness source, and the optional breach lookup has improved error handling and a request timeout.

**Verification:** Python syntax checked. Interactive Streamlit testing remains pending.

[Source code](app.py)
