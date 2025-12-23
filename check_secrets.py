#!/usr/bin/env python3
"""
Security check script to detect potential secrets before committing.
Run this before 'git add' to ensure no secrets are accidentally committed.
"""

import os
import re
import sys
from pathlib import Path

# Patterns for common secrets
SECRET_PATTERNS = {
    'GitHub Token (classic)': r'ghp_[a-zA-Z0-9]{36}',
    'GitHub Token (fine-grained)': r'github_pat_[a-zA-Z0-9_]{82}',
    'GitHub OAuth': r'gho_[a-zA-Z0-9]{36}',
    'GitLab Token': r'glpat-[a-zA-Z0-9_-]{20,}',
    'OpenAI API Key': r'sk-[a-zA-Z0-9]{48}',
    'Slack Token': r'xoxb-[0-9]{10,13}-[0-9]{10,13}-[a-zA-Z0-9]{24}',
    'AWS Access Key': r'AKIA[0-9A-Z]{16}',
    'Generic API Key': r'api[_-]?key["\s:=]+[a-zA-Z0-9_-]{20,}',
    'Generic Secret': r'secret["\s:=]+[a-zA-Z0-9_-]{20,}',
    'Generic Password': r'password["\s:=]+[a-zA-Z0-9_-]{8,}',
}

# Files that should be ignored (already in .gitignore)
IGNORED_FILES = {
    '.env',
    'config.json',
    '.git',
    '__pycache__',
    'exports',
    '.venv',
    'venv',
}

# File extensions to check
CHECK_EXTENSIONS = {'.py', '.sh', '.bat', '.md', '.txt', '.yml', '.yaml', '.json', '.example'}

def should_check_file(file_path):
    """Determine if a file should be checked for secrets."""
    # Skip ignored files/directories
    parts = Path(file_path).parts
    if any(ignored in parts for ignored in IGNORED_FILES):
        return False
    
    # Only check specific extensions
    if Path(file_path).suffix not in CHECK_EXTENSIONS:
        return False
    
    return True

def check_file_for_secrets(file_path):
    """Check a single file for potential secrets."""
    findings = []

    # Placeholder patterns that are safe (example values)
    SAFE_PLACEHOLDERS = [
        'your_github_token_here',
        'your_gitlab_token_here',
        'your_azure_devops_pat_here',
        'your_token_here',
        'your_api_key_here',
        'your_secret_here',
        'your_password_here',
        'example_token',
        'example_key',
        'REPLACE_WITH',
        'INSERT_YOUR',
    ]

    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()

        for secret_type, pattern in SECRET_PATTERNS.items():
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                matched_text = match.group()

                # Skip if it's a safe placeholder
                if any(placeholder in matched_text for placeholder in SAFE_PLACEHOLDERS):
                    continue

                # Get line number
                line_num = content[:match.start()].count('\n') + 1
                findings.append({
                    'file': file_path,
                    'type': secret_type,
                    'line': line_num,
                    'match': matched_text[:20] + '...' if len(matched_text) > 20 else matched_text
                })
    except Exception as e:
        print(f"Warning: Could not read {file_path}: {e}")

    return findings

def main():
    """Main security check function."""
    print("=" * 60)
    print("Security Check - Scanning for Potential Secrets")
    print("=" * 60)
    print()
    
    all_findings = []
    files_checked = 0
    
    # Check all files in current directory and subdirectories
    for root, dirs, files in os.walk('.'):
        # Remove ignored directories from search
        dirs[:] = [d for d in dirs if d not in IGNORED_FILES and not d.startswith('.')]
        
        for file in files:
            file_path = os.path.join(root, file)
            
            if should_check_file(file_path):
                files_checked += 1
                findings = check_file_for_secrets(file_path)
                all_findings.extend(findings)
    
    print(f"Checked {files_checked} files")
    print()
    
    # Check if sensitive files exist and are properly ignored
    print("Checking .gitignore configuration...")
    sensitive_files = ['.env', 'config.json', 'exports/']
    gitignore_ok = True
    
    if os.path.exists('.gitignore'):
        with open('.gitignore', 'r') as f:
            gitignore_content = f.read()
        
        for sensitive_file in sensitive_files:
            if sensitive_file.rstrip('/') in gitignore_content:
                print(f"  ✓ {sensitive_file} is in .gitignore")
            else:
                print(f"  ✗ WARNING: {sensitive_file} is NOT in .gitignore!")
                gitignore_ok = False
    else:
        print("  ✗ WARNING: .gitignore file not found!")
        gitignore_ok = False
    
    print()
    
    # Report findings
    if all_findings:
        print("⚠️  POTENTIAL SECRETS FOUND:")
        print()
        for finding in all_findings:
            print(f"  File: {finding['file']}")
            print(f"  Type: {finding['type']}")
            print(f"  Line: {finding['line']}")
            print(f"  Match: {finding['match']}")
            print()
        print(f"Total: {len(all_findings)} potential secret(s) found")
        print()
        print("❌ DO NOT COMMIT until these are resolved!")
        sys.exit(1)
    elif not gitignore_ok:
        print("⚠️  .gitignore configuration issues found")
        print("❌ Fix .gitignore before committing!")
        sys.exit(1)
    else:
        print("✅ No secrets detected!")
        print("✅ .gitignore properly configured!")
        print()
        print("Safe to commit.")
        sys.exit(0)

if __name__ == '__main__':
    main()

