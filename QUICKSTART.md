# AI Employee - Quick Reference

## 🚀 Start the System

### Windows
```batch
start.bat
```

### Manual Start (Any OS)
```bash
# Terminal 1 - Filesystem Watcher
python scripts/filesystem_watcher.py

# Terminal 2 - Orchestrator  
python scripts/orchestrator.py
```

## 📁 File Flow

```
1. Drop file → AI_Employee_Vault/Drop/
2. Watcher detects → Creates action file in Needs_Action/
3. Orchestrator processes → Creates plan in Plans/
4. Human reviews → Moves to Done/ or Pending_Approval/
```

## 📂 Key Folders

| Folder | Purpose |
|--------|---------|
| `Drop/` | Drop files here for processing |
| `Needs_Action/` | Items waiting to be processed |
| `Plans/` | Task plans created by AI |
| `Pending_Approval/` | Awaiting human decision |
| `Approved/` | Ready for action |
| `Done/` | Completed tasks |

## ⚙️ Configuration

Edit `.env` file:
```bash
VAULT_PATH=./AI_Employee_Vault
DRY_RUN=true          # Set to false for real actions
CHECK_INTERVAL=30     # Seconds between checks
```

## 🧪 Test the System

```bash
# 1. Start both scripts
python scripts/filesystem_watcher.py
python scripts/orchestrator.py

# 2. Drop a test file
echo "Test content" > AI_Employee_Vault/Drop/test.txt

# 3. Check results
ls AI_Employee_Vault/Needs_Action/
ls AI_Employee_Vault/Plans/
```

## 📊 View Dashboard

Open in Obsidian or any text editor:
```
AI_Employee_Vault/Dashboard.md
```

## 🛑 Stop the System

Press `Ctrl+C` in each terminal window.

## 📋 Bronze Tier Checklist

- [x] Obsidian vault structure created
- [x] Dashboard.md with real-time status
- [x] Company_Handbook.md with rules
- [x] Business_Goals.md with objectives
- [x] Filesystem Watcher script
- [x] Orchestrator script
- [x] Configuration files (.env, .gitignore, requirements.txt)
- [x] README.md with documentation
- [x] Tested and working

## 🔗 Next Steps (Silver Tier)

1. Add Gmail Watcher for email monitoring
2. Add WhatsApp integration via Playwright
3. Implement MCP servers for external actions
4. Add scheduled CEO briefings
5. Implement human approval workflow

---

*For full documentation, see README.md*
