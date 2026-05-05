# Contributing to GitDiffLens

Thank you for your interest in contributing to GitDiffLens! 🎉

## How to Contribute

### Reporting Bugs
1. Check if the bug has already been reported in [Issues](https://github.com/gitstq/GitDiffLens/issues)
2. If not, create a new issue with:
   - Clear description of the bug
   - Steps to reproduce
   - Expected vs actual behavior
   - Python version and OS
   - Sample diff that triggers the bug (if applicable)

### Suggesting Features
1. Open an issue with the `[Feature]` tag
2. Describe the feature and its use case
3. Explain how it would benefit users

### Submitting Pull Requests
1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Write code and tests
4. Ensure all tests pass: `python -m pytest tests/ -v`
5. Commit with conventional commit messages:
   - `feat: add new feature`
   - `fix: resolve bug`
   - `docs: update documentation`
   - `test: add tests`
   - `refactor: code restructuring`
6. Push and create a Pull Request

### Code Style
- Follow PEP 8 conventions
- Add docstrings to public functions and classes
- Keep functions focused and small
- Add tests for new functionality

### Development Setup
```bash
git clone https://github.com/gitstq/GitDiffLens.git
cd GitDiffLens
pip install -e .
python -m pytest tests/ -v
```

Thank you for helping make GitDiffLens better! 🙏
