#!/usr/bin/env python3
"""
Filesystem Watcher for AI Employee - Bronze Tier

Monitors a drop folder for new files and creates corresponding action files
in the Needs_Action folder of the Obsidian vault.

Usage:
    python filesystem_watcher.py [--vault-path PATH] [--dry-run]

Environment Variables:
    VAULT_PATH: Path to Obsidian vault (default: ./AI_Employee_Vault)
    DRY_RUN: If 'true', log actions without executing (default: 'false')
    CHECK_INTERVAL: Seconds between checks (default: 30)
"""

import os
import sys
import time
import logging
import hashlib
from pathlib import Path
from datetime import datetime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileCreatedEvent

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('logs/filesystem_watcher.log', mode='a')
    ]
)
logger = logging.getLogger('FilesystemWatcher')


class DropFolderHandler(FileSystemEventHandler):
    """Handles file creation events in the drop folder."""
    
    def __init__(self, vault_path: Path, dry_run: bool = False):
        """
        Initialize the handler.
        
        Args:
            vault_path: Path to the Obsidian vault
            dry_run: If True, log actions without executing
        """
        super().__init__()
        self.vault_path = vault_path
        self.dry_run = dry_run
        self.needs_action = vault_path / 'Needs_Action'
        self.processed_files = set()
        
        # Ensure Needs_Action folder exists
        if not self.dry_run:
            self.needs_action.mkdir(parents=True, exist_ok=True)
    
    def _get_file_hash(self, file_path: Path) -> str:
        """Generate a unique hash for a file based on name and size."""
        try:
            stat = file_path.stat()
            content = f"{file_path.name}_{stat.st_size}_{stat.st_mtime}"
            return hashlib.md5(content.encode()).hexdigest()[:12]
        except Exception as e:
            logger.error(f"Error hashing file {file_path}: {e}")
            return datetime.now().strftime('%Y%m%d%H%M%S')
    
    def _create_action_file(self, source_path: Path) -> Path:
        """
        Create a markdown action file for the dropped file.
        
        Args:
            source_path: Path to the source file
            
        Returns:
            Path to the created action file
        """
        # Generate unique identifier
        file_hash = self._get_file_hash(source_path)
        timestamp = datetime.now().strftime('%Y-%m-%d_%H%M%S')
        
        # Create action file name
        safe_name = source_path.stem.replace(' ', '_').replace('-', '_')
        action_filename = f"FILE_{safe_name}_{timestamp}_{file_hash}.md"
        action_path = self.needs_action / action_filename
        
        # Get file metadata
        try:
            stat = source_path.stat()
            file_size = stat.st_size
            file_type = source_path.suffix.lower()
        except Exception as e:
            logger.error(f"Error reading file metadata: {e}")
            file_size = 0
            file_type = "unknown"
        
        # Create markdown content
        content = f"""---
type: file_drop
original_name: {source_path.name}
original_path: {source_path.absolute()}
size: {file_size} bytes
file_type: {file_type}
received: {datetime.now().isoformat()}
status: pending
priority: medium
---

# File Drop for Processing

## File Information
- **Original Name**: {source_path.name}
- **Size**: {file_size} bytes
- **Type**: {file_type}
- **Received**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Content Preview
*File content should be reviewed and processed by AI Employee*

## Suggested Actions
- [ ] Review file content
- [ ] Categorize file type
- [ ] Extract relevant information
- [ ] Take appropriate action
- [ ] Move to /Done/ when complete

## Notes
*Add any notes or context for processing this file*

---
*Created by Filesystem Watcher v0.1 (Bronze Tier)*
"""
        
        if self.dry_run:
            logger.info(f"[DRY RUN] Would create action file: {action_path}")
            logger.info(f"[DRY RUN] Content preview:\n{content[:500]}...")
        else:
            # Copy the original file to vault (optional - for reference)
            # You can uncomment this if you want to keep copies
            # import shutil
            # dest = self.vault_path / 'Inbox' / source_path.name
            # shutil.copy2(source_path, dest)
            
            # Write the action file
            action_path.write_text(content, encoding='utf-8')
            logger.info(f"Created action file: {action_path}")
        
        return action_path
    
    def on_created(self, event):
        """
        Handle file creation events.
        
        Args:
            event: FileSystemEvent object
        """
        # Ignore directory events
        if event.is_directory:
            return
        
        source_path = Path(event.src_path)
        
        # Skip hidden files and temporary files
        if source_path.name.startswith('.') or source_path.suffix in ['.tmp', '.swp']:
            logger.debug(f"Ignoring temporary file: {source_path}")
            return
        
        # Generate hash to prevent duplicate processing
        file_hash = self._get_file_hash(source_path)
        
        if file_hash in self.processed_files:
            logger.debug(f"File already processed: {source_path}")
            return
        
        try:
            logger.info(f"New file detected: {source_path.name}")
            action_path = self._create_action_file(source_path)
            self.processed_files.add(file_hash)
            
            # Log to dashboard (optional enhancement)
            self._update_dashboard(source_path, action_path)
            
        except Exception as e:
            logger.error(f"Error processing file {source_path}: {e}", exc_info=True)
    
    def _update_dashboard(self, source_path: Path, action_path: Path):
        """
        Update the dashboard with the new file drop.
        
        Args:
            source_path: Path to the source file
            action_path: Path to the created action file
        """
        dashboard_path = self.vault_path / 'Dashboard.md'
        
        if not dashboard_path.exists():
            logger.warning(f"Dashboard not found: {dashboard_path}")
            return
        
        try:
            content = dashboard_path.read_text(encoding='utf-8')
            
            # Update the inbox status count
            needs_action_count = len(list(self.needs_action.glob('*.md')))
            
            # Add to recent activity
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M')
            activity_line = f"- [{timestamp}] File dropped: {source_path.name} → {action_path.name}\n"
            
            # Find the Recent Activity section and add the new entry
            if '## ✅ Recent Activity' in content:
                # Insert after the header
                parts = content.split('## ✅ Recent Activity')
                if '*No recent activity*' in parts[1]:
                    parts[1] = parts[1].replace('*No recent activity*', activity_line)
                else:
                    parts[1] = activity_line + parts[1]
                content = '## ✅ Recent Activity'.join(parts)
            
            # Update the count
            content = content.replace(
                '| Needs_Action | 0 |',
                f'| Needs_Action | {needs_action_count} |'
            )
            
            if self.dry_run:
                logger.info(f"[DRY RUN] Would update Dashboard.md")
            else:
                dashboard_path.write_text(content, encoding='utf-8')
                logger.info("Updated Dashboard.md")
                
        except Exception as e:
            logger.error(f"Error updating dashboard: {e}")


class FilesystemWatcher:
    """Main watcher class that orchestrates the file monitoring."""
    
    def __init__(self, vault_path: str, drop_path: str = None, 
                 check_interval: int = 30, dry_run: bool = False):
        """
        Initialize the filesystem watcher.
        
        Args:
            vault_path: Path to the Obsidian vault
            drop_path: Path to the drop folder (default: vault/Drop)
            check_interval: Seconds between checks (default: 30)
            dry_run: If True, log actions without executing
        """
        self.vault_path = Path(vault_path)
        self.drop_path = Path(drop_path) if drop_path else self.vault_path / 'Drop'
        self.check_interval = check_interval
        self.dry_run = dry_run
        
        # Ensure paths exist
        if not self.dry_run:
            self.vault_path.mkdir(parents=True, exist_ok=True)
            self.drop_path.mkdir(parents=True, exist_ok=True)
        
        # Set up the handler and observer
        self.event_handler = DropFolderHandler(self.vault_path, dry_run)
        self.observer = Observer()
        
        logger.info(f"FilesystemWatcher initialized")
        logger.info(f"  Vault Path: {self.vault_path.absolute()}")
        logger.info(f"  Drop Path: {self.drop_path.absolute()}")
        logger.info(f"  Check Interval: {check_interval}s")
        logger.info(f"  Dry Run: {dry_run}")
    
    def start(self):
        """Start the filesystem watcher."""
        if self.dry_run:
            logger.info("[DRY RUN] Would start watching for file changes...")
            logger.info("[DRY RUN] Press Ctrl+C to stop")
            
            # Run a single check in dry-run mode
            try:
                files = list(self.drop_path.glob('*'))
                if files:
                    logger.info(f"[DRY RUN] Found {len(files)} files in drop folder")
                    for f in files:
                        if not f.name.startswith('.'):
                            logger.info(f"[DRY RUN] Would process: {f.name}")
                else:
                    logger.info("[DRY RUN] Drop folder is empty")
            except Exception as e:
                logger.error(f"[DRY RUN] Error checking drop folder: {e}")
            
            return
        
        try:
            self.observer.schedule(
                self.event_handler,
                str(self.drop_path),
                recursive=False
            )
            self.observer.start()
            logger.info(f"Watching for file changes in {self.drop_path}")
            logger.info("Press Ctrl+C to stop")
            
            while True:
                time.sleep(self.check_interval)
                
        except KeyboardInterrupt:
            logger.info("Received shutdown signal")
            self.stop()
        except Exception as e:
            logger.error(f"Watcher error: {e}", exc_info=True)
            self.stop()
            raise
    
    def stop(self):
        """Stop the filesystem watcher."""
        logger.info("Stopping filesystem watcher...")
        self.observer.stop()
        self.observer.join()
        logger.info("Filesystem watcher stopped")


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Filesystem Watcher for AI Employee - Bronze Tier'
    )
    parser.add_argument(
        '--vault-path',
        type=str,
        default=os.getenv('VAULT_PATH', './AI_Employee_Vault'),
        help='Path to Obsidian vault'
    )
    parser.add_argument(
        '--drop-path',
        type=str,
        default=None,
        help='Path to drop folder (default: vault/Drop)'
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
        default=int(os.getenv('CHECK_INTERVAL', '30')),
        help='Check interval in seconds'
    )
    
    args = parser.parse_args()
    
    # Create logs directory
    Path('logs').mkdir(exist_ok=True)
    
    # Create and start watcher
    watcher = FilesystemWatcher(
        vault_path=args.vault_path,
        drop_path=args.drop_path,
        check_interval=args.interval,
        dry_run=args.dry_run
    )
    
    watcher.start()


if __name__ == '__main__':
    main()
