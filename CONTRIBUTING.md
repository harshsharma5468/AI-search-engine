# Contributing to AI Search Engine

Thank you for considering contributing! Here's how to get started.

## Development Setup

1. **Fork the repository** on GitHub
2. **Clone your fork**:
   ```bash
   git clone https://github.com/your-username/ai-search-engine.git
   cd ai-search-engine
   ```

3. **Create a feature branch**:
   ```bash
   git checkout -b feature/your-feature-name
   ```

4. **Set up your environment**:
   ```bash
   cp .env.example .env
   docker compose up --build
   ```

## Code Style

### Python (Backend)
- Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/)
- Use type hints
- Format with `black`
- Lint with `pylint`

```bash
# Backend style checks
cd backend
black app/
pylint app/
```

### TypeScript/React (Frontend)
- Use ESLint + Prettier
- Follow [React best practices](https://react.dev/)
- Use hooks and functional components

```bash
# Frontend style checks
cd frontend
npm run lint
npm run format
```

## Testing

### Backend
```bash
cd backend
pytest tests/
```

### Frontend
```bash
cd frontend
npm test
```

## Making Changes

1. **Before**: Create an [issue](https://github.com/yourusername/ai-search-engine/issues) describing your change
2. **During**: Commit frequently with clear messages:
   ```bash
   git commit -m "feat: add hybrid search ranking"
   git commit -m "fix: handle empty document uploads gracefully"
   ```
3. **After**: Push and create a Pull Request

### Commit Message Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types**: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`  
**Scope**: `backend`, `frontend`, `docker`, `db`

Examples:
```
feat(backend): add reranking with cross-encoders
fix(frontend): handle missing API response gracefully
docs(readme): update deployment section
```

## Pull Request Process

1. **Update documentation** if you changed behavior
2. **Add tests** for new features
3. **Ensure all checks pass**:
   - Unit tests
   - Linting
   - Type checking
4. **Link the issue**: Add `Closes #123` in PR description
5. **Wait for review** - maintainers will provide feedback

## Reporting Issues

### Bug Reports
Include:
- OS and Docker version
- Steps to reproduce
- Expected vs. actual behavior
- Error logs
- Environment variables (sanitize secrets!)

### Feature Requests
Include:
- Use case
- Proposed solution
- Alternatives considered
- Examples/mockups if applicable

## Code Review Guidelines

- Be respectful and constructive
- Ask clarifying questions
- Suggest improvements politely
- Approve once satisfied

## Release Process

Only maintainers can release. Releases follow [Semantic Versioning](https://semver.org/):
- `MAJOR`: Breaking changes
- `MINOR`: New features
- `PATCH`: Bug fixes

## Questions?

- 💬 [Open a discussion](https://github.com/yourusername/ai-search-engine/discussions)
- 📧 Email maintainers
- 🐛 [Report an issue](https://github.com/yourusername/ai-search-engine/issues)

## License

By contributing, you agree your code will be licensed under the MIT License.

---

Happy coding! 🚀
