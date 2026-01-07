# Getting Started with GitHub Copilot

<img src="https://octodex.github.com/images/Professortocat_v2.png" align="right" height="200px" />

Hey Arkadeep7439!

Mona here. I'm done preparing your exercise. Hope you enjoy! 💚

Remember, it's self-paced so feel free to take a break! ☕️

[![](https://img.shields.io/badge/Go%20to%20Exercise-%E2%86%92-1f883d?style=for-the-badge&logo=github&labelColor=197935)](https://github.com/Arkadeep7439/skills-getting-started-with-github-copilot/issues/1)

---

&copy; 2025 GitHub &bull; [Code of Conduct](https://www.contributor-covenant.org/version/2/1/code_of_conduct/code_of_conduct.md) &bull; [MIT License](https://gh.io/mit)

---

## Banking management system 🔧

A simple banking system implemented in Python with in-memory core logic and optional SQLite persistence.

### Features ✅

- Create customers and accounts
- Deposit, withdraw, and transfer funds
- Transaction history and balance queries
- Optional SQLite persistence via `--db` for the CLI
- Unit tests with `pytest`

### Quickstart 💡

- Run CLI (in-memory DB):

  ```bash
  python -m src.cli create-customer "Alice" alice@example.com
  python -m src.cli --db bank.db create-account <customer_id>
  python -m src.cli --db bank.db deposit <account_id> 100.00
  python -m src.cli --db bank.db balance <account_id>
  ```

- Run tests:

  ```bash
  pytest
  ```

---

