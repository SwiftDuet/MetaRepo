#!/usr/bin/env python3
"""PreToolUse hook: refuse to create branches or worktrees in the meta-repo.

The meta-repo only records which submodule commits go together, so its
commits go straight on main (see CLAUDE.md). The submodules are separate
repositories and are not affected.

Reads the hook's JSON on stdin. For Bash, it looks for git commands that
create a branch or a worktree and works out which repository each one runs
in (following `cd` and `git -C`); for EnterWorktree, it checks the session's
directory. When the repository is the meta-repo, it denies the call.
"""

import json
import os
import re
import shlex
import subprocess
import sys

META_ROOT = os.path.realpath(os.path.join(os.path.dirname(__file__), "..", ".."))

REASON = (
    "This is the SwiftDuet meta-repo: never create branches or worktrees in it "
    "(CLAUDE.md). Commit submodule pointers directly on main. Branches inside a "
    "submodule are a separate matter: run the command in the submodule's directory."
)

# git options that take a value as the next argument, before the subcommand.
GIT_OPTS_WITH_VALUE = {"-c", "--git-dir", "--work-tree", "--namespace", "--exec-path"}

# `git branch` flags that mean it isn't creating a branch.
BRANCH_NON_CREATING = {
    "-d", "-D", "--delete", "-l", "--list", "-a", "--all", "-r", "--remotes",
    "-v", "-vv", "--verbose", "--show-current", "--merged", "--no-merged",
    "--contains", "--no-contains", "--points-at", "-u", "--set-upstream-to",
    "--unset-upstream", "--edit-description", "--format", "--sort",
}


def toplevel(directory):
    try:
        out = subprocess.run(
            ["git", "-C", directory, "rev-parse", "--show-toplevel"],
            capture_output=True, text=True, timeout=10,
        )
    except Exception:
        return None
    if out.returncode != 0:
        return None
    return os.path.realpath(out.stdout.strip())


def is_meta(directory):
    return toplevel(directory) == META_ROOT


def creates_branch(sub, args):
    if sub == "worktree":
        return bool(args) and args[0] == "add"
    if sub == "checkout":
        return any(a in ("-b", "-B", "--orphan") or re.match(r"^-[a-zA-Z]*[bB]", a) for a in args)
    if sub == "switch":
        return any(a in ("-c", "-C", "--create", "--force-create", "--orphan")
                   or a.startswith(("--create=", "--force-create=")) for a in args)
    if sub == "branch":
        if any(a.split("=")[0] in BRANCH_NON_CREATING for a in args):
            return False
        return any(not a.startswith("-") for a in args)
    return False


def check_git(words, directory):
    """words starts with 'git'. Returns True if it creates a branch in the meta-repo."""
    i = 1
    while i < len(words):
        w = words[i]
        if w == "-C" and i + 1 < len(words):
            directory = os.path.join(directory, os.path.expanduser(words[i + 1]))
            i += 2
        elif w in GIT_OPTS_WITH_VALUE and i + 1 < len(words):
            i += 2
        elif w.startswith("-"):
            i += 1
        else:
            break
    if i >= len(words):
        return False
    return creates_branch(words[i], words[i + 1:]) and is_meta(directory)


HEREDOC = re.compile(r"<<-?\s*(['\"]?)([A-Za-z_]\w*)\1")
OPERATORS = set(";&|()\n")


def strip_heredocs(command):
    """Remove heredoc bodies, which are data (a commit message, say), not commands."""
    lines = command.split("\n")
    out, delimiters = [], []
    for line in lines:
        if delimiters:
            if line.strip() == delimiters[0]:
                delimiters.pop(0)
            continue
        out.append(line)
        delimiters.extend(m.group(2) for m in HEREDOC.finditer(line))
    return "\n".join(out)


def simple_commands(command):
    """Split into simple commands on ; & | ( ) and newlines outside quotes."""
    lexer = shlex.shlex(strip_heredocs(command), posix=True, punctuation_chars=";&|()\n")
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    lexer.commenters = "#"
    words = []
    try:
        for token in lexer:
            if token and set(token) <= OPERATORS:
                if words:
                    yield words
                words = []
            else:
                words.append(token)
    except ValueError:
        pass  # unbalanced quotes: check what was read so far
    if words:
        yield words


def check_bash(command, cwd):
    directory = cwd
    for words in simple_commands(command):
        # Drop leading env assignments and wrappers.
        while words and (re.match(r"^\w+=", words[0]) or words[0] in ("command", "env", "(", "{")):
            words = words[1:]
        if not words:
            continue
        if words[0] in ("cd", "pushd") and len(words) > 1:
            directory = os.path.join(directory, os.path.expanduser(words[1]))
        elif os.path.basename(words[0]) == "git" and check_git(words, directory):
            return True
    return False


def deny():
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": REASON,
        }
    }))
    sys.exit(0)


def main():
    data = json.load(sys.stdin)
    tool = data.get("tool_name", "")
    cwd = data.get("cwd") or os.getcwd()
    if tool == "Bash":
        if check_bash(data.get("tool_input", {}).get("command", ""), cwd):
            deny()
    elif tool == "EnterWorktree":
        if is_meta(cwd):
            deny()


if __name__ == "__main__":
    main()
