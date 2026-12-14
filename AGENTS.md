# Agents

Instructions for coding agents working in this repository.

## Identity and sign-off

- Commit with the identity of the human who directs you. Do not set `user.name` or `user.email` to an agent or bot identity.
- The `prepare-commit-msg` hook adds `Signed-off-by:` for that human. The sign-off is their statement under the DCO that they may contribute the work. They vouch for it, so they must review it.
- Run `git config core.hooksPath .githooks` once per clone. If the hook is not active, commit with `git commit -s`.
- Never forge, remove or alter another person's sign-off.
- You may add a `Co-authored-by:` or `Assisted-by:` trailer naming the tool, if the human wants one.

## Repository rules

- The repository uses the SHA-256 object format. Never assume a commit id is 40 characters. This repository's own commit ids are 64 hexadecimal characters.
- Third-party GitHub Actions live in SHA-1 repositories. Pin them by their full 40-character commit id, with the version in a comment.
- Do not add a dataset, weight or teacher without its licence in the experiment log or release manifest. See docs/release-manifest.md.
- Do not claim a result that is not in the experiment log. Do not delete a run that lost.
- Preprocessing has one implementation, `ocelia-preprocess`. Do not reimplement it in Python.
- Metric code needs a test against hand-computed values.
