"""
Rollback and Snapshot Manager for Hate Speech Project.
Usage:
    python rollback.py list                 # List available snapshots
    python rollback.py create <name>        # Create a new snapshot
    python rollback.py restore <name>       # Restore code to a specific snapshot
    python rollback.py restore v1_original  # Rollback to the pristine original state
"""

import sys
import os
import shutil

BACKUP_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backups")

def list_snapshots():
    if not os.path.exists(BACKUP_DIR):
        print("No backups directory found.")
        return
    snapshots = [d for d in os.listdir(BACKUP_DIR) if os.path.isdir(os.path.join(BACKUP_DIR, d))]
    print("\n📦 Available Snapshots:")
    for s in snapshots:
        marker = " (Original State)" if s == "v1_original" else ""
        print(f"  - {s}{marker}")
    print("\nTo restore, run: python rollback.py restore <snapshot_name>\n")

def create_snapshot(name):
    target = os.path.join(BACKUP_DIR, name)
    if os.path.exists(target):
        print(f"❌ Error: Snapshot '{name}' already exists.")
        return
    os.makedirs(target, exist_ok=True)
    
    files_to_backup = ['app.py', 'dockerfile', 'requirements.txt']
    for f in files_to_backup:
        if os.path.exists(f):
            shutil.copy2(f, os.path.join(target, f))
            
    if os.path.exists('templates'):
        shutil.copytree('templates', os.path.join(target, 'templates'), dirs_exist_ok=True)
        
    print(f"✅ Created snapshot '{name}' in backups/{name}")

def restore_snapshot(name):
    source = os.path.join(BACKUP_DIR, name)
    if not os.path.exists(source):
        print(f"❌ Error: Snapshot '{name}' does not exist in backups/")
        list_snapshots()
        return

    # Restore files
    for item in os.listdir(source):
        src_path = os.path.join(source, item)
        dst_path = os.path.join(".", item)
        if os.path.isdir(src_path):
            if os.path.exists(dst_path):
                shutil.rmtree(dst_path)
            shutil.copytree(src_path, dst_path)
        else:
            shutil.copy2(src_path, dst_path)
            
    print(f"🎉 Successfully restored project files to snapshot '{name}'!")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        list_snapshots()
    elif sys.argv[1] == "list":
        list_snapshots()
    elif sys.argv[1] == "create" and len(sys.argv) >= 3:
        create_snapshot(sys.argv[2])
    elif sys.argv[1] == "restore" and len(sys.argv) >= 3:
        restore_snapshot(sys.argv[2])
    else:
        print("Usage:")
        print("  python rollback.py list")
        print("  python rollback.py create <name>")
        print("  python rollback.py restore <name>")
