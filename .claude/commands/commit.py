#!/usr/bin/env python3
"""
Git commit and push command for Claude Code
Usage: /commit [optional message]
"""

import subprocess
import sys
import os
from datetime import datetime

def run_command(cmd, check=True):
    """Run a shell command and return output"""
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            check=check
        )
        return result.stdout.strip(), result.returncode
    except subprocess.CalledProcessError as e:
        return e.stdout.strip() + "\n" + e.stderr.strip(), e.returncode

def get_git_status():
    """Get current git status"""
    stdout, _ = run_command("git status --porcelain", check=False)
    return stdout

def get_branch_name():
    """Get current branch name"""
    stdout, _ = run_command("git rev-parse --abbrev-ref HEAD", check=False)
    return stdout

def get_remote_url():
    """Get remote repository URL"""
    stdout, _ = run_command("git remote get-url origin 2>/dev/null || echo 'No remote configured'", check=False)
    return stdout

def generate_commit_message():
    """Generate a commit message based on changes"""
    stdout, _ = run_command("git diff --name-only --staged 2>/dev/null | head -10", check=False)

    files = stdout.split('\n') if stdout else []

    if not files or files[0] == '':
        return f"chore: update files - {datetime.now().strftime('%Y-%m-%d %H:%M')}"

    # Categorize changes
    has_code = any(f.endswith(('.py', '.js', '.ts', '.java', '.go', '.rs')) for f in files)
    has_docs = any(f.endswith(('.md', '.rst', '.txt')) for f in files)
    has_config = any(f.endswith(('.json', '.yaml', '.yml', '.toml', '.ini')) for f in files)

    if has_code and not has_docs:
        return f"feat: implement core functionality"
    elif has_docs:
        return f"docs: update documentation"
    elif has_config:
        return f"config: update configuration files"
    else:
        return f"chore: update project files - {datetime.now().strftime('%Y-%m-%d %H:%M')}"

def main():
    """Main commit command logic"""
    # Check if we're in a git repository
    if not os.path.exists('.git'):
        print("❌ Error: Not a git repository")
        print("   Run 'git init' to initialize a git repository")
        sys.exit(1)

    # Check git status
    status = get_git_status()
    if not status:
        print("📋 Working tree clean")
        print("   No changes to commit")
        sys.exit(0)

    # Show current status
    print("📊 Git Status:")
    print("─" * 60)
    stdout, _ = run_command("git status -sb", check=False)
    print(stdout)
    print("─" * 60)

    # Get commit message
    if len(sys.argv) > 1:
        message = " ".join(sys.argv[1:])
    else:
        message = generate_commit_message()
        print(f"\n📝 Generated commit message: {message}")

    # Add all changes
    print("\n📦 Adding changes to staging area...")
    stdout, code = run_command("git add -A", check=False)
    if code != 0:
        print(f"❌ Failed to add changes: {stdout}")
        sys.exit(1)

    # Show staged files
    stdout, _ = run_command("git diff --cached --name-only", check=False)
    files = stdout.split('\n') if stdout else []
    print(f"   Added {len(files)} file(s) to staging area")

    # Commit
    print(f"\n💾 Creating commit...")
    stdout, code = run_command(f'git commit -m "{message}"', check=False)
    if code != 0:
        print(f"❌ Failed to create commit: {stdout}")
        sys.exit(1)

    # Get commit hash
    commit_hash, _ = run_command("git rev-parse --short HEAD", check=False)
    print(f"   ✅ Commit created: {commit_hash}")

    # Get branch name
    branch = get_branch_name()
    print(f"   📍 Branch: {branch}")

    # Check remote
    remote = get_remote_url()
    if "No remote" in remote:
        print("\n⚠️  Warning: No remote repository configured")
        print("   To push to GitHub, run:")
        print("   git remote add origin https://github.com/username/repo.git")
    else:
        print(f"   🌐 Remote: {remote}")

        # Push
        print(f"\n🚀 Pushing to remote...")
        stdout, code = run_command(f"git push origin {branch}", check=False)
        if code != 0:
            print(f"❌ Failed to push: {stdout}")
            sys.exit(1)
        print(f"   ✅ Successfully pushed to {branch}")

    # Final summary
    print("\n" + "=" * 60)
    print("✅ Commit and push completed successfully!")
    print("=" * 60)

if __name__ == "__main__":
    main()
