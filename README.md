# Job Hunter

[![CI](https://github.com/smokethecookie/job-hunter/actions/workflows/ci.yml/badge.svg)](https://github.com/smokethecookie/job-hunter/actions/workflows/ci.yml)

An MCP-powered job application assistant that automates research, fit analysis, and outreach drafting.

## What it does

Give it a job posting URL or "Role @ Company" and it will:

1. **Research the company** — Claude summarizes what they do, culture and tech stack, using web search or the `research_company` tool, which fetches the company website and about page
2. **Analyze your fit** — compares job requirements to your CV, identifies matches and gaps
3. **Suggest contacts** — who to reach out to and how to find them
4. **Draft outreach** — personalized email ready to send
5. **Generate PDF report** — professional document with all findings
6. **Track applications** — a local JSON tracker of where you've applied and each application's status
7. **Daily reminders** — a macOS dialog asks you to follow up on applications with no update after 7 days

## Tech Stack

- **Python** — core language
- **MCP (Model Context Protocol)** — Claude integration
- **httpx + BeautifulSoup** — web scraping
- **ReportLab** — PDF generation
- **JSON** — application tracking
- **cron + osascript** — daily reminder automation

## Installation

### Prerequisites

- Python 3.11+
- macOS (for the reminder dialogs)
- Claude Code (VS Code extension)

### Setup
```bash
# Clone the repo
git clone https://github.com/smokethecookie/job-hunter.git
cd job-hunter

# Create virtual environment
cd mcp-servers/hunter
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Register with Claude Code
npx @anthropic-ai/claude-code mcp add hunter -s user $(pwd)/venv/bin/python $(pwd)/server.py
```

### Configuration

1. Create a `CLAUDE.md` file in the project root with your CV/background
2. Restart VS Code
3. Test with `/mcp` to verify connection

### Automation Setup (optional)

Set up daily reminders for follow-ups:
```bash
crontab -e
```

Add this line (runs at 9am daily):
```
0 9 * * * /path/to/job-hunter/mcp-servers/hunter/venv/bin/python /path/to/job-hunter/automation/reminder.py
```

## Usage

### Full Analysis (recommended)
```
Full analysis: Software Engineer @ Company
```

or
```
Full analysis: https://company.com/jobs/12345
```

This runs the complete pipeline and generates a PDF report.

### Individual Tools

| Command | Description |
|---------|-------------|
| `full_analysis(input)` | Run complete pipeline (URL or "Role @ Company") |
| `analyze_job(url)` | Parse a job posting URL |
| `analyze_role(role, company)` | Search and analyze by role name |
| `research_company(name, url)` | Research a company |
| `analyze_fit(requirements)` | Compare requirements to your CV |
| `find_contacts(company)` | Get contact-finding strategies |
| `draft_outreach(...)` | Draft a personalized message |
| `generate_report(...)` | Create PDF report |
| `save_application(...)` | Track an application |
| `update_application(id, status)` | Change an application's status or notes |
| `list_applications()` | View tracked applications |

## Project Structure
```
job-hunter/
├── CLAUDE.md                 # Your CV and preferences (git-ignored)
├── README.md
├── mcp-servers/
│   └── hunter/
│       ├── server.py         # MCP server with all tools
│       ├── config.py         # Configuration
│       ├── requirements.txt
│       └── venv/             # Virtual environment (git-ignored)
├── automation/
│   └── reminder.py           # Daily follow-up reminders
├── data/
│   ├── applications.json     # Application tracker (git-ignored)
│   └── reports/              # Generated PDFs (git-ignored)
└── docs/
    └── setup-guide.md
```

## Automation

The `reminder.py` script checks for applications marked "applied" at least 7 days ago. It shows a macOS dialog asking for an update:

- **Interviewing** — marks as interviewing
- **Rejected** — marks as rejected
- **Snooze** — skips for now

Set it up with cron to run daily.

## Example Output

The tool generates professional PDF reports containing:
- Company research summary
- Fit analysis (matches, gaps, score out of 10)
- Contact suggestions
- Ready-to-send outreach draft

## How I built this

I built Job Hunter with Claude Code as my main development tool. My role was deciding what the tool should do, breaking it into small MCP tools, and reviewing and testing what the agent produced. The agent wrote much of the implementation, and I wrote and reworked parts of it myself.

A few decisions I made along the way:

- **Small, composable tools.** Each step (parse a posting, research a company, compare against my CV, draft outreach, save to the tracker) is its own MCP tool, so I can run the whole pipeline with `full_analysis` or call one step on its own.
- **A human stays in the loop.** The analysis runs end to end without stopping, but it only produces drafts and a report. Nothing is ever sent; I decide what to send myself.
- **Personal data stays local.** My CV lives in a git-ignored `CLAUDE.md` and the tracker and reports in a git-ignored `data/` folder, so nothing personal ends up in the repo.
- **Tested on real use.** I use it in my own job search, from assessing postings to tracking where I've applied.

Later I added tests and a CI pipeline. The first CI run caught a real problem: `mcp` wasn't pinned, and a fresh install pulled version 2, where `FastMCP` no longer exists, so the server would crash on startup for anyone installing it new. I pinned it to `mcp<2`.

## Testing

Tests cover the application tracker, follow-up reminders, report filenames and PDF generation (including text with `<`, `&` and markdown bold). They run against a temporary data folder, so your own `data/` is never touched.

```bash
pip install pytest ruff
ruff check .
pytest -v
```

GitHub Actions runs the same lint and tests on every push and pull request, on Python 3.11 and 3.12 (`.github/workflows/ci.yml`).

## License

MIT, see [LICENSE](LICENSE).
