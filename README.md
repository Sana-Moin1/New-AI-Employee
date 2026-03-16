# AI Employee - Bronze Tier

> **Personal AI Employee Hackathon 0: Building Autonomous FTEs in 2026**

A local-first, agent-driven, human-in-the-loop autonomous digital worker that manages personal and business affairs 24/7.

## 🏆 Tier Status: Bronze

This is the **Bronze Tier** implementation of the Personal AI Employee, including:
- ✅ Obsidian vault with Dashboard and templates
- ✅ Filesystem Watcher for file drop processing
- ✅ Orchestrator for task management
- ✅ Human-in-the-loop approval workflow
- ✅ Comprehensive logging and audit trails

## 📋 Table of Contents

- [Quick Start](#-quick-start)
- [Architecture](#-architecture)
- [Installation](#-installation)
- [Usage](#-usage)
- [Folder Structure](#-folder-structure)
- [Configuration](#-configuration)
- [Testing](#-testing)
- [Troubleshooting](#-troubleshooting)
- [Next Steps](#-next-steps)

## 🚀 Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Copy environment template
cp .env.example .env

# 3. Edit .env with your settings
# Set DRY_RUN=true for testing

# 4. Start the Filesystem Watcher
python scripts/filesystem_watcher.py

# 5. In another terminal, start the Orchestrator
python scripts/orchestrator.py

# 6. Drop a file into AI_Employee_Vault/Drop/
# Watch it get processed!
```

## 🏗 Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    PERSONAL AI EMPLOYEE                     │
│                      (Bronze Tier)                          │
└─────────────────────────────────────────────────────────────┘

┌─────────────────┐     ┌──────────────────────────────────────┐
│   User Drops    │────▶│     Filesystem Watcher               │
│   File in Drop  │     │  (Monitors Drop folder)              │
└─────────────────┘     └──────────────┬───────────────────────┘
                                       │
                                       ▼
┌──────────────────────────────────────────────────────────────┐
│                    OBSIDIAN VAULT                            │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │ Needs_Action│  │   Plans/    │  │  Pending_Approval   │  │
│  │   (inbox)   │  │  (task plans│  │  (awaiting human)   │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │  Approved/  │  │   Done/     │  │   Dashboard.md      │  │
│  │(ready action)│  │ (completed) │  │   (status overview) │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
└──────────────────────────────────────────────────────────────┘
                                       │
                                       ▼
                              ┌────────────────┐
                              │  Orchestrator  │
                              │ (Task Manager) │
                              └────────────────┘
```

### Key Components

| Component | Purpose | Script |
|-----------|---------|--------|
| **Filesystem Watcher** | Monitors Drop folder for new files | `scripts/filesystem_watcher.py` |
| **Orchestrator** | Manages task processing flow | `scripts/orchestrator.py` |
| **Obsidian Vault** | Local knowledge base & state | `AI_Employee_Vault/` |
| **Dashboard** | Real-time status overview | `AI_Employee_Vault/Dashboard.md` |
| **Company Handbook** | Rules of engagement | `AI_Employee_Vault/Company_Handbook.md` |

## 📦 Installation

### Prerequisites

| Software | Version | Purpose |
|----------|---------|---------|
| Python | 3.10+ | Script runtime |
| pip | Latest | Package manager |
| Obsidian | v1.10.6+ | Knowledge base (optional for viewing) |
| Claude Code | Latest | AI reasoning engine |

### Step-by-Step Setup

#### 1. Clone/Download Repository

```bash
cd New-AI-Employee
```

#### 2. Create Virtual Environment (Recommended)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```

#### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

#### 4. Configure Environment

```bash
# Copy template
cp .env.example .env

# Edit with your settings (use notepad, vscode, etc.)
# Key settings:
# - VAULT_PATH: Path to vault (default: ./AI_Employee_Vault)
# - DRY_RUN: Set to 'true' for testing
# - CHECK_INTERVAL: Seconds between checks (default: 30)
```

#### 5. Verify Installation

```bash
# Test filesystem watcher (dry run)
python scripts/filesystem_watcher.py --dry-run

# Test orchestrator (dry run)
python scripts/orchestrator.py --dry-run
```

## 📖 Usage

### Starting the System

#### Option 1: Run Both Scripts (Recommended)

Open **two terminal windows**:

**Terminal 1 - Filesystem Watcher:**
```bash
python scripts/filesystem_watcher.py
```

**Terminal 2 - Orchestrator:**
```bash
python scripts/orchestrator.py
```

#### Option 2: Run Single Cycle

```bash
# Single check (no continuous monitoring)
python scripts/filesystem_watcher.py --dry-run
python scripts/orchestrator.py --dry-run
```

### Processing Files

1. **Drop a file** into `AI_Employee_Vault/Drop/`
   - Any file type supported: `.txt`, `.pdf`, `.docx`, `.csv`, etc.

2. **Watcher detects** the file and creates an action file in `Needs_Action/`

3. **Orchestrator processes** the action file and creates a plan in `Plans/`

4. **Review the plan** in `AI_Employee_Vault/Plans/`

5. **Move to Done** when complete (or implement approval workflow)

### Command-Line Options

#### Filesystem Watcher

```bash
python scripts/filesystem_watcher.py [OPTIONS]

Options:
  --vault-path PATH    Path to Obsidian vault
  --drop-path PATH     Path to drop folder (default: vault/Drop)
  --dry-run            Log actions without executing
  --interval SECONDS   Check interval (default: 30)
```

#### Orchestrator

```bash
python scripts/orchestrator.py [OPTIONS]

Options:
  --vault-path PATH    Path to Obsidian vault
  --claude-command CMD Claude Code command (default: 'claude')
  --dry-run            Log actions without executing
  --interval SECONDS   Check interval (default: 60)
```

## 📁 Folder Structure

```
New-AI-Employee/
├── AI_Employee_Vault/          # Obsidian vault (created on first run)
│   ├── Dashboard.md            # Real-time status overview
│   ├── Company_Handbook.md     # Rules of engagement
│   ├── Business_Goals.md       # Objectives and metrics
│   ├── Drop/                   # ← Drop files here
│   ├── Inbox/                  # Raw incoming items
│   ├── Needs_Action/           # Items requiring processing
│   ├── Plans/                  # Task plans
│   ├── Pending_Approval/       # Awaiting human decision
│   ├── Approved/               # Ready for action
│   ├── Rejected/               # Declined actions
│   ├── Done/                   # Completed tasks
│   ├── Accounting/             # Financial records
│   ├── Logs/                   # Activity logs
│   ├── Briefings/              # CEO reports
│   └── Invoices/               # Generated invoices
├── scripts/
│   ├── filesystem_watcher.py   # File monitoring script
│   └── orchestrator.py         # Task orchestration
├── logs/                        # Application logs
├── .env                         # Environment variables (create from .env.example)
├── .env.example                 # Environment template
├── .gitignore                   # Git ignore rules
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

## ⚙️ Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `VAULT_PATH` | `./AI_Employee_Vault` | Path to Obsidian vault |
| `DRY_RUN` | `true` | Log actions without executing |
| `CHECK_INTERVAL` | `30` | Seconds between checks |
| `CLAUDE_COMMAND` | `claude` | Claude Code command |
| `LOG_LEVEL` | `INFO` | Logging level |

### Security Best Practices

1. **Never commit `.env`** - Contains configuration that may include secrets
2. **Use `DRY_RUN=true`** during development
3. **Review logs regularly** - Check `logs/` folder for activity
4. **Set payment thresholds** - Configure `PAYMENT_APPROVAL_THRESHOLD`

## 🧪 Testing

### Test the Filesystem Watcher

```bash
# 1. Start watcher in dry-run mode
python scripts/filesystem_watcher.py --dry-run

# 2. Create a test file
echo "Test content" > AI_Employee_Vault/Drop/test_file.txt

# 3. Watch logs for detection
# Expected: "New file detected: test_file.txt"
```

### Test the Orchestrator

```bash
# 1. Create a test action file manually
cat > AI_Employee_Vault/Needs_Action/TEST_2026-01-07.md << EOF
---
type: test
priority: low
status: pending
---

# Test Item

This is a test item for processing.
EOF

# 2. Run orchestrator in dry-run mode
python scripts/orchestrator.py --dry-run

# 3. Check for plan creation
# Expected: "Would create plan: PLAN_test_..."
```

### Full Integration Test

```bash
# 1. Start both scripts in separate terminals
# Terminal 1
python scripts/filesystem_watcher.py

# Terminal 2
python scripts/orchestrator.py

# 2. Drop a file
echo "Integration test" > AI_Employee_Vault/Drop/integration_test.txt

# 3. Watch both logs
# Watcher should detect and create action file
# Orchestrator should process and create plan

# 4. Check Results folder
ls AI_Employee_Vault/Needs_Action/
ls AI_Employee_Vault/Plans/
```

## 🔧 Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Watcher doesn't detect files | Wrong drop path | Check `VAULT_PATH` in `.env` |
| Plans not created | Orchestrator not running | Start orchestrator script |
| Permission errors | Folder access | Run as administrator or check folder permissions |
| Python errors | Missing dependencies | Run `pip install -r requirements.txt` |

### Debug Mode

```bash
# Enable debug logging
export LOG_LEVEL=DEBUG

# Run with verbose output
python scripts/filesystem_watcher.py --dry-run -v
```

### Check Logs

```bash
# View recent logs
tail -f logs/filesystem_watcher.log
tail -f logs/orchestrator.log
```

## 🎯 Next Steps (Silver Tier)

After mastering Bronze Tier, consider adding:

1. **Gmail Watcher** - Monitor email inbox
2. **WhatsApp Integration** - Process messages via Playwright
3. **MCP Servers** - Enable external actions (email send, payments)
4. **Scheduled Briefings** - Monday Morning CEO reports
5. **Cloud Deployment** - Run 24/7 on a VM

## 📚 Resources

- [Full Hackathon Blueprint](./Personal%20AI%20Employee%20Hackathon%200_%20Building%20Autonomous%20FTEs%20in%202026%20(1).md)
- [Company Handbook](./AI_Employee_Vault/Company_Handbook.md)
- [Claude Code Documentation](https://claude.com/product/claude-code)
- [Obsidian Documentation](https://help.obsidian.md/)

## 🤝 Contributing

This is a hackathon project. Feel free to:
- Fork and enhance
- Add new watcher scripts
- Improve the approval workflow
- Share your tier progress

## 📄 License

This project is part of the Personal AI Employee Hackathon 0. Share and learn!

---

*Built with ❤️ for the Personal AI Employee Hackathon 0 - Building Autonomous FTEs in 2026*
