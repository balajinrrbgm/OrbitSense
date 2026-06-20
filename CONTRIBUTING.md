# Contributing to OrbitSense

Thank you for your interest in contributing to OrbitSense! This project was born from the GitLab Transcend Hackathon and we welcome contributions of all kinds.

## Getting Started

1. Fork this project on GitLab
2. Clone your fork locally
3. Create a feature branch: `git checkout -b feature/my-feature`
4. Make your changes
5. Submit a Merge Request

## Development Setup

### Prerequisites
- Python 3.10+
- GitLab CLI (`glab`) v1.94+
- Node.js 18+ (for dashboard development)
- Access to a GitLab group with Orbit enabled

### Local Development

```bash
# Clone the project
git clone https://gitlab.com/your-username/orbit-sense.git
cd orbit-sense

# Install Python dependencies
pip install -r requirements.txt

# Test Orbit connectivity
glab orbit remote status

# Run the dashboard locally
cd dashboard
python -m http.server 8080
```

## Project Structure

- `config.yaml` — Flow definition for GitLab Duo Agent Platform
- `.gitlab/duo/skills/` — Agent skill definitions
- `scripts/` — Python utilities for Orbit queries
- `dashboard/` — Web visualization dashboard
- `examples/` — Sample data and reports

## Code Style

- Python: Follow PEP 8
- JavaScript: Use ES6+ features, prefer `const`/`let` over `var`
- YAML: 2-space indentation
- Markdown: Use ATX-style headers

## Reporting Issues

Please file issues on the GitLab project with:
- A clear description of the problem
- Steps to reproduce
- Expected vs actual behavior
- Your environment (OS, GitLab version, etc.)

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
