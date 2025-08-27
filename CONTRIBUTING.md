# Contributing to Qwen Image Edit API

Thank you for your interest in contributing to the Qwen Image Edit API for Mac Silicon! This project aims to make AI image editing accessible to all Mac Silicon users.

## How to Contribute

### Reporting Issues

1. **Check existing issues** first to avoid duplicates
2. Use the issue templates when available
3. Include your Mac Silicon model (M1/M2/M3/M4) in bug reports
4. Provide clear reproduction steps
5. Include error messages and logs

### Submitting Pull Requests

1. **Fork the repository** and create your branch from `main`
2. **Write clear commit messages** following conventional commits:
   - `feat:` for new features
   - `fix:` for bug fixes
   - `docs:` for documentation changes
   - `test:` for test additions
   - `perf:` for performance improvements
   - `refactor:` for code refactoring

3. **Follow code style**:
   ```bash
   # Format code
   black main.py test_api.py
   
   # Sort imports
   isort main.py test_api.py
   
   # Check linting
   flake8 main.py test_api.py
   ```

4. **Test your changes**:
   ```bash
   # Run the API
   python main.py
   
   # In another terminal, run tests
   python test_api.py
   ```

5. **Update documentation** if needed

### Development Setup

```bash
# Clone your fork
git clone https://github.com/yourusername/qwen-image-edit-api.git
cd qwen-image-edit-api

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install in development mode
pip install -e ".[dev]"

# Install pre-commit hooks (optional)
pre-commit install
```

### Testing on Different Mac Silicon Models

We especially welcome contributions from users with different Mac Silicon models:

- **M1**: Test with memory constraints
- **M2**: Verify performance improvements
- **M3**: Test advanced features
- **M4**: Optimize for latest capabilities

Please include your chip model in PR descriptions.

### Areas We Need Help

1. **Performance Optimization**: Improve processing speed for each chip
2. **Memory Management**: Better handling for different RAM configurations
3. **Model Integration**: Support for additional Qwen models
4. **Error Handling**: More graceful error recovery
5. **Documentation**: Tutorials, examples, and guides
6. **Testing**: Unit tests, integration tests, benchmarks
7. **UI/Frontend**: Web interface for the API

### Code Review Process

1. Maintainers will review PRs within 3-5 days
2. Address review feedback promptly
3. PRs need at least one approval to merge
4. All CI checks must pass

### Community Guidelines

- Be respectful and constructive
- Help others in discussions and issues
- Share your experiences with different Mac models
- Credit others' work appropriately

### Getting Help

- Open a discussion for questions
- Join our community chat (if available)
- Check the documentation and FAQ first

## Recognition

Contributors will be recognized in:
- The README contributors section
- Release notes
- Special thanks in documentation

Thank you for making AI image editing better for the Mac community!