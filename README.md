```
   _____ _ _   _____       _
  / ____(_) | |  __ \     | |
 | |  __ _| |_| |__) |   _| |___  ___
 | | |_ | | __|  ___/ | | | / __|/ _ \
 | |__| | | |_| |   | |_| | \__ \  __/
  \_____|_|\__|_|    \__,_|_|___/\___|
```

<p align="center">
  <strong>A beautiful terminal dashboard that visualizes your Git repository's pulse.</strong>
</p>

<p align="center">
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/python-3.8%2B-blue?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.8+"></a>
  <a href="https://opensource.org/licenses/MIT"><img src="https://img.shields.io/badge/license-MIT-green?style=for-the-badge" alt="License MIT"></a>
  <a href="https://pypi.org/project/gitpulse/"><img src="https://img.shields.io/badge/pypi-v1.0.0-orange?style=for-the-badge&logo=pypi&logoColor=white" alt="PyPI"></a>
  <a href="https://github.com/yourusername/gitpulse/actions"><img src="https://img.shields.io/badge/build-passing-brightgreen?style=for-the-badge" alt="Build"></a>
</p>

---

See commit activity, contributor stats, code frequency, and more -- all in your terminal. No browser needed, no external services, just pure terminal beauty powered by [Rich](https://github.com/Textualize/rich).

## Features

- **Interactive Dashboard** -- Full terminal dashboard with commit activity, contributor rankings, and repository overview
- **Daily Activity Chart** -- Visual bar chart of commits per day over your chosen time window
- **Hourly Distribution** -- See when your team is most active throughout the day
- **Top Contributors** -- Ranked contributor list with commit counts and visual bars
- **Language Breakdown** -- Detect and display the languages used in your repository
- **Quick Summary** -- Get a fast overview of repository health in one command
- **Branch Support** -- Analyze any branch, not just the default
- **Configurable Time Range** -- Look back 7 days, 30 days, 90 days, or any custom range
- **Zero Config** -- Works out of the box on any Git repository
- **Lightweight** -- Only two dependencies: `click` and `rich`

## Installation

Install from PyPI:

```bash
pip install gitpulse
```

Or install from source:

```bash
git clone https://github.com/yourusername/gitpulse.git
cd gitpulse
pip install -e .
```

## Usage

### Launch the Full Dashboard

```bash
# Analyze the current directory
gitpulse dashboard

# Analyze a specific repository
gitpulse dashboard /path/to/repo

# Analyze the last 7 days
gitpulse dashboard --days 7

# Analyze a specific branch
gitpulse dashboard --branch feature/new-ui
```

### Quick Summary

```bash
gitpulse summary
gitpulse summary /path/to/repo --days 90
```

### Top Contributors

```bash
gitpulse contributors
gitpulse contributors --top 5
```

### Language Breakdown

```bash
gitpulse languages
gitpulse languages /path/to/repo
```

### Run as a Python Module

```bash
python -m gitpulse dashboard
python -m gitpulse summary --days 14
```

## Screenshots

<p align="center">
  <em>Full dashboard view with commit activity, contributors, and recent commits</em>
</p>

```
  _____ _ _   _____       _
 / ____(_) | |  __ \     | |
| |  __ _| |_| |__) |   _| |___  ___
| | |_ | | __|  ___/ | | | / __|/ _ \
| |__| | | |_| |   | |_| | \__ \  __/
 \_____|_|\__|_|    \__,_|_|___/\___|

 +--------- Repository Overview ---------+
 | Repository   /home/user/my-project    |
 | Branch       main                     |
 | Period       Last 30 days             |
 | Total Commits  142                    |
 | Contributors   8                      |
 | Lines Added    +12,847                |
 | Lines Removed  -3,291                 |
 +----------------------------------------+

 +-------- Daily Commit Activity ---------+
 | 02-01 ████████████░░░░░░░░ 12         |
 | 02-02 ██████░░░░░░░░░░░░░░  6         |
 | 02-03 ████████████████████ 20         |
 | 02-04 ██████████░░░░░░░░░░ 10         |
 +----------------------------------------+
```

## Configuration

GitPulse works out of the box with no configuration. All options are passed via CLI flags:

| Option       | Flag           | Default | Description                        |
|--------------|----------------|---------|------------------------------------|
| Path         | `PATH`         | `.`     | Path to the Git repository         |
| Days         | `--days, -d`   | `30`    | Number of days to look back        |
| Branch       | `--branch, -b` | `None`  | Specific branch to analyze         |
| Top          | `--top, -t`    | `10`    | Number of top contributors to show |

### Environment Variables

| Variable             | Description                     |
|----------------------|---------------------------------|
| `GITPULSE_DEFAULT_DAYS` | Override the default time range |

## How It Works

GitPulse reads data directly from your local Git repository using `git log` and other Git commands. It does **not** require any API tokens, network access, or external services. Everything runs locally on your machine.

1. **Commit Parsing** -- Reads the git log with a structured format to extract commits, authors, and timestamps
2. **Stat Aggregation** -- Aggregates insertions, deletions, daily/hourly distributions, and contributor rankings
3. **Language Detection** -- Walks the file tree and maps extensions to programming languages
4. **Rich Rendering** -- Uses the Rich library to produce beautiful, colorful terminal output with tables, panels, and charts

## Development

```bash
# Clone the repository
git clone https://github.com/yourusername/gitpulse.git
cd gitpulse

# Create a virtual environment
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Install in development mode
pip install -e ".[dev]"

# Run tests
pytest tests/
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss what you would like to change.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License -- see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [Rich](https://github.com/Textualize/rich) -- Beautiful terminal rendering
- [Click](https://github.com/pallets/click) -- Elegant CLI creation
- Inspired by tools like `git-stats`, `onefetch`, and `lazygit`

---

<p align="center">
  Made with care for developers who love their terminal.
</p>
