# New-AI-Employee Project Context

## Project Overview

This is a **Personal AI Employee** hackathon project that builds an autonomous digital worker capable of managing personal and business affairs 24/7. The system uses **Claude Code** as the reasoning engine and **Obsidian** (local Markdown) as the management dashboard, following a local-first, agent-driven, human-in-the-loop architecture.

### Core Concept

A "Digital FTE" (Full-Time Equivalent) - an AI agent that works nearly 9,000 hours/year vs a human's 2,000, with 85-90% cost savings per task. The AI proactively manages:
- **Personal Affairs**: Gmail, WhatsApp, Bank transactions
- **Business Operations**: Social Media, Payments, Project Tasks, Accounting

### Architecture Components

| Layer | Component | Purpose |
|-------|-----------|---------|
| **Brain** | Claude Code | Reasoning engine with Ralph Wiggum persistence loop |
| **Memory/GUI** | Obsidian Vault | Dashboard, knowledge base, state management |
| **Senses** | Python Watchers | Monitor Gmail, WhatsApp, filesystems |
| **Hands** | MCP Servers | External actions (email, browser, payments) |

### Key Design Patterns

1. **Watcher Pattern**: Lightweight Python scripts monitor inputs and create `.md` files in `/Needs_Action/` folder
2. **Ralph Wiggum Loop**: Stop hook that keeps Claude iterating until tasks are complete
3. **Human-in-the-Loop**: Sensitive actions require approval via file movement (`/Pending_Approval/` → `/Approved/`)
4. **Claim-by-Move Rule**: Prevents double-work in multi-agent scenarios

## Directory Structure

```
New-AI-Employee/
├── .qwen/skills/           # Qwen agent skills (browsing-with-playwright)
├── skills-lock.json        # Skill version lock file
├── README.md               # Project readme
├── QWEN.md                 # This context file
└── Personal AI Employee Hackathon...md  # Full architectural blueprint
```

### Expected Obsidian Vault Structure (to be created)

```
Vault/
├── Dashboard.md            # Real-time summary
├── Company_Handbook.md     # Rules of engagement
├── Business_Goals.md       # Q1/Q2 objectives
├── Inbox/                  # Raw incoming items
├── Needs_Action/           # Items requiring processing
├── In_Progress/<agent>/    # Claimed tasks
├── Pending_Approval/       # Awaiting human approval
├── Approved/               # Approved actions
├── Done/                   # Completed tasks
├── Accounting/             # Bank transactions, invoices
├── Plans/                  # Multi-step task plans
└── Briefings/              # CEO briefing reports
```

## Building and Running

### Prerequisites

| Component | Version | Purpose |
|-----------|---------|---------|
| Claude Code | Active subscription | Primary reasoning engine |
| Obsidian | v1.10.6+ | Knowledge base & dashboard |
| Python | 3.13+ | Watcher scripts & orchestration |
| Node.js | v24+ LTS | MCP servers & automation |
| GitHub Desktop | Latest | Version control |

### Setup Commands

```bash
# 1. Create Obsidian vault named "AI_Employee_Vault"

# 2. Verify Claude Code
claude --version

# 3. Set up Python project with UV
uv init

# 4. Install Playwright MCP dependencies
npm install -g @playwright/mcp@latest

# 5. Start Playwright MCP server (for browser automation)
bash .qwen/skills/browsing-with-playwright/scripts/start-server.sh

# 6. Verify server
python3 .qwen/skills/browsing-with-playwright/scripts/verify.py
```

### Running Watchers

```bash
# Gmail Watcher (example)
python watchers/gmail_watcher.py

# WhatsApp Watcher
python watchers/whatsapp_watcher.py

# Filesystem Watcher
python watchers/filesystem_watcher.py
```

### Starting Claude Code with Ralph Wiggum Loop

```bash
# Start autonomous task processing
/ralph-loop "Process all files in /Needs_Action, move to /Done when complete" \
  --completion-promise "TASK_COMPLETE" \
  --max-iterations 10
```

### Scheduled Operations

```bash
# Mac/Linux: Add to crontab
0 8 * * * claude "Generate Monday Morning CEO Briefing"

# Windows: Task Scheduler
schtasks /create /tn "AI_Employee_Daily" /tr "claude 'Daily Briefing'" /sc daily /st 08:00
```

## Development Conventions

### File Naming Conventions

- Action files: `TYPE_Description_YYYY-MM-DD.md`
- Approval requests: `APPROVAL_REQUIRED_Action_Description.md`
- Plans: `Plan_ProjectName_YYYY-MM-DD.md`
- Briefings: `YYYY-MM-DD_Day_Briefing.md`

### Markdown Frontmatter Schema

All action files use YAML frontmatter:

```yaml
---
type: email|whatsapp|payment|task
from: Sender Name
priority: high|medium|low
status: pending|in_progress|approved|done
created: 2026-01-07T10:30:00Z
---
```

### Agent Skills Implementation

All AI functionality should be implemented as [Agent Skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview):
- Skills are reusable, composable units of AI behavior
- Use the `browsing-with-playwright` skill for web automation tasks
- Skills enable consistent behavior across different tasks

### Testing Practices

1. **Unit Testing**: Test individual watcher scripts in isolation
2. **Integration Testing**: Verify watcher → Claude → MCP flow
3. **Human-in-the-Loop Testing**: Ensure approval workflows function correctly
4. **Error Recovery**: Test graceful degradation on API failures

### Security Rules

- **Secrets never sync**: `.env`, tokens, WhatsApp sessions, banking credentials stay local
- **Cloud owns**: Email triage, draft replies, social post drafts (draft-only)
- **Local owns**: Approvals, WhatsApp session, payments/banking, final send/post actions

## Key Workflows

### 1. Email Processing Workflow

```
1. Gmail Watcher detects unread important email
2. Creates EMAIL_<id>.md in /Needs_Action/
3. Claude reads, drafts reply, saves to /Pending_Approval/
4. User moves to /Approved/
5. Email MCP sends reply
6. Task moved to /Done/
```

### 2. Payment Approval Workflow

```
1. Finance Watcher detects transaction > $500
2. Creates APPROVAL_REQUIRED_Payment_Description.md
3. User reviews and moves to /Approved/ or /Rejected/
4. If approved: MCP executes payment
5. Log updated in /Accounting/
```

### 3. Monday Morning CEO Briefing

```
1. Scheduled trigger (Sunday night/Monday 8 AM)
2. Claude reads Business_Goals.md, Tasks/Done, Bank_Transactions.md
3. Generates briefing with:
   - Revenue summary
   - Completed tasks
   - Bottlenecks identified
   - Proactive suggestions (cost optimization, etc.)
4. Saves to /Briefings/YYYY-MM-DD_Monday_Briefing.md
```

## MCP Server Configuration

Configure in `~/.config/claude-code/mcp.json`:

```json
{
  "servers": [
    {
      "name": "email",
      "command": "node",
      "args": ["/path/to/email-mcp/index.js"],
      "env": {
        "GMAIL_CREDENTIALS": "/path/to/credentials.json"
      }
    },
    {
      "name": "browser",
      "command": "npx",
      "args": ["@playwright/mcp"],
      "env": {
        "HEADLESS": "true"
      }
    }
  ]
}
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Watcher not detecting items | Check API credentials, increase check interval |
| Claude exits prematurely | Verify Ralph Wiggum stop hook is configured |
| MCP action fails | Check server logs, verify credentials |
| Browser automation fails | Restart Playwright MCP server |
| Vault sync conflicts | Use claim-by-move rule, single-writer for Dashboard.md |

## References

- [Personal AI Employee Hackathon Blueprint](./Personal%20AI%20Employee%20Hackathon%200_%20Building%20Autonomous%20FTEs%20in%202026%20(1).md) - Full architectural documentation
- [Playwright Tools Reference](./.qwen/skills/browsing-with-playwright/references/playwright-tools.md) - Browser automation commands
- [Ralph Wiggum Pattern](https://github.com/anthropics/claude-code/tree/main/.claude/plugins/ralph-wiggum) - Persistence loop implementation
- [Agent Skills Documentation](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) - Skill implementation guide

## Research Meetings

- **When**: Wednesdays at 10:00 PM PKT
- **Where**: [Zoom](https://us06web.zoom.us/j/87188707642?pwd=a9XloCsinvn1JzICbPc2YGUvWTbOTr.1) (ID: 871 8870 7642, Passcode: 744832)
- **Archive**: [YouTube](https://www.youtube.com/@panaversity)
