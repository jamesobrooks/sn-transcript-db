# Contributing

Contributions are welcome! Please follow these guidelines.

## Getting Started

1. Fork the repository
2. Clone your fork
3. Run `uv sync` to install dependencies

## Development Workflow

1. Create a branch for your feature
2. Make your changes
3. Run tests: `pytest tests/`
4. Run lint: `ruff check src/ tests/`
5. Format: `ruff format src/ tests/`
6. Commit with a clear message

## Code Style

- Use ruff for linting and formatting
- Follow existing patterns in the codebase
- Keep modules focused and small

## Testing

- Add tests for new functionality
- Ensure all tests pass before submitting

## Commit Messages

Use clear, descriptive commit messages that explain what changed and why.