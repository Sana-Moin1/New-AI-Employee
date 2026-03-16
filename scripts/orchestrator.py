#!/usr/bin/env python3
"""
Orchestrator for AI Employee - Bronze Tier

Master process that:
1. Watches the Needs_Action folder for pending items
2. Triggers Claude Code to process items
3. Manages file movement between folders
4. Implements basic error handling and logging

Usage:
    python orchestrator.py [--vault-path PATH] [--dry-run] [--claude-command CMD]

Environment Variables:
    VAULT_PATH: Path to Obsidian vault (default: ./AI_Employee_Vault)
    DRY_RUN: If 'true', log actions without executing (default: 'false')
    CLAUDE_COMMAND: Claude Code command (default: 'claude')
    CHECK_INTERVAL: Seconds between checks (default: 60)
"""

import os
import sys
import time
import logging
import subprocess
import shutil
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('logs/orchestrator.log', mode='a')
    ]
)
logger = logging.getLogger('Orchestrator')


class Orchestrator:
    """Main orchestrator class for AI Employee Bronze Tier."""
    
    def __init__(self, vault_path: str, claude_command: str = 'claude',
                 check_interval: int = 60, dry_run: bool = False):
        """
        Initialize the orchestrator.
        
        Args:
            vault_path: Path to the Obsidian vault
            claude_command: Command to run Claude Code
            check_interval: Seconds between checks
            dry_run: If True, log actions without executing
        """
        self.vault_path = Path(vault_path)
        self.claude_command = claude_command
        self.check_interval = check_interval
        self.dry_run = dry_run
        
        # Define folder paths
        self.needs_action = self.vault_path / 'Needs_Action'
        self.plans = self.vault_path / 'Plans'
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.done = self.vault_path / 'Done'
        self.rejected = self.vault_path / 'Rejected'
        self.logs = self.vault_path / 'Logs'
        
        # Ensure all folders exist
        if not self.dry_run:
            for folder in [self.needs_action, self.plans, self.pending_approval,
                          self.approved, self.done, self.rejected, self.logs]:
                folder.mkdir(parents=True, exist_ok=True)
        
        # Track processed files to avoid duplicates
        self.processed_files = set()
        
        logger.info(f"Orchestrator initialized")
        logger.info(f"  Vault Path: {self.vault_path.absolute()}")
        logger.info(f"  Claude Command: {claude_command}")
        logger.info(f"  Check Interval: {check_interval}s")
        logger.info(f"  Dry Run: {dry_run}")
    
    def get_pending_items(self) -> List[Path]:
        """
        Get list of pending items in Needs_Action folder.
        
        Returns:
            List of paths to pending markdown files
        """
        if not self.needs_action.exists():
            return []
        
        items = []
        for f in self.needs_action.glob('*.md'):
            file_hash = f"{f.name}_{f.stat().st_mtime}"
            if file_hash not in self.processed_files:
                items.append(f)
        
        # Sort by modification time (oldest first)
        items.sort(key=lambda x: x.stat().st_mtime)
        return items
    
    def get_approved_items(self) -> List[Path]:
        """
        Get list of approved items ready for action.
        
        Returns:
            List of paths to approved markdown files
        """
        if not self.approved.exists():
            return []
        
        return list(self.approved.glob('*.md'))
    
    def process_with_claude(self, item_path: Path) -> bool:
        """
        Process an item using Claude Code.
        
        Args:
            item_path: Path to the item to process
            
        Returns:
            True if processing was successful
        """
        logger.info(f"Processing item: {item_path.name}")
        
        if self.dry_run:
            logger.info(f"[DRY RUN] Would process with Claude Code")
            logger.info(f"[DRY RUN] Reading: {item_path}")
            content = item_path.read_text(encoding='utf-8')
            logger.info(f"[DRY RUN] Content preview:\n{content[:500]}...")
            return True
        
        try:
            # Read the item content
            content = item_path.read_text(encoding='utf-8')
            
            # Create a prompt for Claude
            prompt = self._create_claude_prompt(item_path, content)
            
            # Run Claude Code
            logger.info(f"Invoking Claude Code...")
            
            # Option 1: Run Claude interactively (requires user input)
            # For autonomous operation, we'll write a plan file instead
            
            # Create a plan file for this item
            plan_path = self._create_plan_file(item_path, content)
            
            if plan_path:
                logger.info(f"Created plan: {plan_path}")
                
                # Update dashboard
                self._update_dashboard('processed', item_path, plan_path)
                
                # Log the action
                self._log_action('process', item_path, plan_path, 'success')
                
                return True
            else:
                logger.error("Failed to create plan file")
                return False
                
        except Exception as e:
            logger.error(f"Error processing item: {e}", exc_info=True)
            self._log_action('process', item_path, None, 'error', str(e))
            return False
    
    def _create_claude_prompt(self, item_path: Path, content: str) -> str:
        """
        Create a prompt for Claude Code to process an item.
        
        Args:
            item_path: Path to the item
            content: Content of the item
            
        Returns:
            Prompt string for Claude
        """
        return f"""You are the AI Employee (Bronze Tier). Process the following item from the Needs_Action folder.

Item: {item_path.name}
Path: {item_path.absolute()}

Content:
{content}

Your tasks:
1. Analyze the item and determine what action is needed
2. Create a plan file in /Plans/ with specific steps
3. If human approval is needed, create a file in /Pending_Approval/
4. If the item is complete, move it to /Done/
5. Update the Dashboard.md with your actions

Remember the rules in Company_Handbook.md:
- Always log your actions
- Request approval for sensitive actions
- Never act outside your authorization matrix
- When in doubt, ask for human review

Respond with your analysis and planned actions."""
    
    def _create_plan_file(self, item_path: Path, content: str) -> Optional[Path]:
        """
        Create a plan file for processing an item.
        
        In Bronze Tier, this creates a structured plan that Claude Code
        would normally generate. In higher tiers, Claude generates this.
        
        Args:
            item_path: Path to the item
            content: Content of the item
            
        Returns:
            Path to the created plan file, or None if failed
        """
        try:
            timestamp = datetime.now().strftime('%Y-%m-%d_%H%M%S')
            safe_name = item_path.stem.replace(' ', '_').replace('-', '_')[:30]
            plan_filename = f"PLAN_{safe_name}_{timestamp}.md"
            plan_path = self.plans / plan_filename
            
            # Extract metadata from content
            file_type = "Unknown"
            priority = "Medium"
            
            if '---' in content:
                # Parse frontmatter
                parts = content.split('---')
                if len(parts) >= 2:
                    frontmatter = parts[1]
                    if 'type:' in frontmatter:
                        for line in frontmatter.split('\n'):
                            if 'type:' in line:
                                file_type = line.split(':')[1].strip()
                            if 'priority:' in line:
                                priority = line.split(':')[1].strip()
            
            plan_content = f"""---
created: {datetime.now().isoformat()}
source: {item_path.name}
type: {file_type}
priority: {priority}
status: pending_review
---

# Plan for Processing: {item_path.name}

## Objective
Process the incoming item and determine appropriate actions.

## Analysis
*AI Employee to analyze the content and provide assessment*

## Steps
- [ ] Review item content
- [ ] Categorize and prioritize
- [ ] Determine required actions
- [ ] Execute or request approval
- [ ] Move to /Done/ when complete

## Notes
*Add notes during processing*

---
*Created by Orchestrator v0.1 (Bronze Tier)*
"""
            
            if self.dry_run:
                logger.info(f"[DRY RUN] Would create plan: {plan_path}")
            else:
                plan_path.write_text(plan_content, encoding='utf-8')
            
            return plan_path
            
        except Exception as e:
            logger.error(f"Error creating plan file: {e}", exc_info=True)
            return None
    
    def move_to_done(self, item_path: Path) -> bool:
        """
        Move an item to the Done folder.
        
        Args:
            item_path: Path to the item to move
            
        Returns:
            True if successful
        """
        try:
            if self.dry_run:
                logger.info(f"[DRY RUN] Would move to Done: {item_path.name}")
                return True
            
            dest = self.done / item_path.name
            shutil.move(str(item_path), str(dest))
            logger.info(f"Moved to Done: {item_path.name}")
            
            # Mark as processed
            file_hash = f"{item_path.name}_{item_path.stat().st_mtime}"
            self.processed_files.add(file_hash)
            
            return True
            
        except Exception as e:
            logger.error(f"Error moving to Done: {e}")
            return False
    
    def _update_dashboard(self, action: str, source: Path, dest: Path = None):
        """
        Update the dashboard with recent activity.
        
        Args:
            action: Type of action (processed, moved, approved, etc.)
            source: Source file path
            dest: Destination file path (optional)
        """
        dashboard_path = self.vault_path / 'Dashboard.md'
        
        if not dashboard_path.exists():
            logger.warning(f"Dashboard not found: {dashboard_path}")
            return
        
        try:
            content = dashboard_path.read_text(encoding='utf-8')
            
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M')
            
            if action == 'processed':
                activity_line = f"- [{timestamp}] Processed: {source.name}"
                if dest:
                    activity_line += f" → {dest.name}"
                activity_line += "\n"
            elif action == 'approved':
                activity_line = f"- [{timestamp}] Approved: {source.name}\n"
            elif action == 'completed':
                activity_line = f"- [{timestamp}] Completed: {source.name}\n"
            else:
                activity_line = f"- [{timestamp}] {action}: {source.name}\n"
            
            # Update Recent Activity section
            if '## ✅ Recent Activity' in content:
                parts = content.split('## ✅ Recent Activity')
                if '*No recent activity*' in parts[1]:
                    parts[1] = parts[1].replace('*No recent activity*', activity_line)
                else:
                    parts[1] = activity_line + parts[1]
                content = '## ✅ Recent Activity'.join(parts)
            
            # Update counts
            needs_action_count = len(list(self.needs_action.glob('*.md'))) if self.needs_action.exists() else 0
            pending_approval_count = len(list(self.pending_approval.glob('*.md'))) if self.pending_approval.exists() else 0
            done_count = len(list(self.done.glob('*.md'))) if self.done.exists() else 0
            
            content = content.replace(
                '| Needs_Action | 0 |',
                f'| Needs_Action | {needs_action_count} |'
            )
            content = content.replace(
                '| Pending Approvals | 0 |',
                f'| Pending Approvals | {pending_approval_count} |'
            )
            
            if self.dry_run:
                logger.info(f"[DRY RUN] Would update Dashboard.md")
            else:
                dashboard_path.write_text(content, encoding='utf-8')
                logger.info("Updated Dashboard.md")
                
        except Exception as e:
            logger.error(f"Error updating dashboard: {e}")
    
    def _log_action(self, action_type: str, source: Path, dest: Path, 
                    status: str, error: str = None):
        """
        Log an action to the logs folder.
        
        Args:
            action_type: Type of action
            source: Source file path
            dest: Destination file path
            status: success/error
            error: Error message if applicable
        """
        if self.dry_run:
            logger.info(f"[DRY RUN] Would log action: {action_type} - {status}")
            return
        
        try:
            log_file = self.logs / f"{datetime.now().strftime('%Y-%m-%d')}.jsonl"
            
            log_entry = {
                'timestamp': datetime.now().isoformat(),
                'action_type': action_type,
                'source': str(source),
                'dest': str(dest) if dest else None,
                'status': status,
                'error': error
            }
            
            import json
            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(log_entry) + '\n')
                
        except Exception as e:
            logger.error(f"Error logging action: {e}")
    
    def run_cycle(self):
        """Run one processing cycle."""
        logger.debug("Running processing cycle...")
        
        # Get pending items
        pending = self.get_pending_items()
        
        if pending:
            logger.info(f"Found {len(pending)} pending item(s)")
            
            for item in pending:
                success = self.process_with_claude(item)
                
                if success:
                    # For Bronze Tier, we create a plan but don't auto-complete
                    # The user reviews and moves items manually
                    logger.info(f"Successfully processed: {item.name}")
                else:
                    logger.error(f"Failed to process: {item.name}")
        else:
            logger.debug("No pending items")
        
        # Check for approved items (for future implementation)
        approved = self.get_approved_items()
        if approved:
            logger.info(f"Found {len(approved)} approved item(s) ready for action")
            # In Bronze Tier, we just log these
            for item in approved:
                logger.info(f"  Approved: {item.name}")
    
    def start(self):
        """Start the orchestrator main loop."""
        logger.info("Starting Orchestrator...")
        logger.info("Press Ctrl+C to stop")
        
        if self.dry_run:
            logger.info("[DRY RUN] Running single cycle...")
            self.run_cycle()
            logger.info("[DRY RUN] Complete")
            return
        
        try:
            while True:
                self.run_cycle()
                time.sleep(self.check_interval)
                
        except KeyboardInterrupt:
            logger.info("Received shutdown signal")
            logger.info("Orchestrator stopped")
        except Exception as e:
            logger.error(f"Orchestrator error: {e}", exc_info=True)
            raise


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Orchestrator for AI Employee - Bronze Tier'
    )
    parser.add_argument(
        '--vault-path',
        type=str,
        default=os.getenv('VAULT_PATH', './AI_Employee_Vault'),
        help='Path to Obsidian vault'
    )
    parser.add_argument(
        '--claude-command',
        type=str,
        default=os.getenv('CLAUDE_COMMAND', 'claude'),
        help='Claude Code command'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        default=os.getenv('DRY_RUN', 'false').lower() == 'true',
        help='Log actions without executing'
    )
    parser.add_argument(
        '--interval',
        type=int,
        default=int(os.getenv('CHECK_INTERVAL', '60')),
        help='Check interval in seconds'
    )
    
    args = parser.parse_args()
    
    # Create logs directory
    Path('logs').mkdir(exist_ok=True)
    
    # Create and start orchestrator
    orchestrator = Orchestrator(
        vault_path=args.vault_path,
        claude_command=args.claude_command,
        check_interval=args.interval,
        dry_run=args.dry_run
    )
    
    orchestrator.start()


if __name__ == '__main__':
    main()
