# Agents

Instructions for coding agents working in this repository.

## How we work

- Core work goes straight to `main` as small semantic commits, with no PRs. Directing an agent is consent to sign off its commits. Never commit without a sign-off, and never bypass the hooks.
- Every experiment is one Pkl file amending `experiments/Experiment.pkl`: context, method, results. Leave out anything that does not help a reader follow it.
- Every number states where it comes from: measured (experiment id), derived (show the arithmetic) or assumed (say whose). Never decide on an assumed number without flagging it. See docs/budgets.md.

## Identity

- Run `mise install` once per clone. It installs the hooks, which add and check the sign-off.
- Commit with the identity of the human who directs you, never an agent or bot identity. The sign-off is their DCO statement. They review the work before any release.
- Never forge, remove or alter another person's sign-off.
- You may add an `Assisted-by:` trailer naming the tool, if the human wants one.

## Repository rules

- The repository uses the SHA-256 object format. Its commit ids are 64 hexadecimal characters, never 40.
- Third-party GitHub Actions live in SHA-1 repositories. Pin them by their full 40-character commit id, with the version in a comment.
- Do not add a dataset, weight or teacher without its licence in the experiment or release manifest. See docs/release-manifest.md.
- Teachers only supply training targets. No released weight starts from a teacher's weights.
- Report search quality for every language in `data.LOCALES`, not only as a mean.
- Do not claim a result that is not in an experiment. Do not delete an experiment that lost.
- Preprocessing has one implementation, `ocelia-preprocess`. Do not reimplement it in Python. For image work beyond it, use our `gamut` crates.
- Metric code needs a test against hand-computed values.
