# Commit and Push to GitHub

Commit all changes and push to GitHub repository.

## Usage

Type `/commit` or `/commit [commit message]`

## Steps

1. Check current git status
2. Review changes (staged and unstaged)
3. Add all changes to staging area
4. Create commit with descriptive message
5. Push to remote repository

## Example Messages

If no message provided, will generate based on changes:
- "feat: add user authentication module"
- "fix: resolve database connection timeout"
- "docs: update API documentation"
- "refactor: optimize query performance"

## Safety Checks

- Will NOT commit if:
  - No changes detected
  - Working tree is clean
  - No git repository found
  - Remote repository not configured

## Output

Shows:
- Files added to staging
- Commit hash
- Branch name
- Push status
- Remote URL
