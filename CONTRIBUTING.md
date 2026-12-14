# Contributing

Ocelia is at the design stage. Issues and design discussion are the most useful contributions now.

## Requirements

- Git 2.41 or newer. The repository uses the SHA-256 object format, and older Git cannot clone it.
- Every commit carries a Developer Certificate of Origin sign-off. A CI check fails a pull request with any commit that lacks one.

## Setup

```sh
git clone https://github.com/visualcommons/ocelia.git
cd ocelia
git config core.hooksPath .githooks
```

The `prepare-commit-msg` hook then adds the sign-off for you:

```
Signed-off-by: Your Name <you@example.org>
```

It uses `git config user.name` and `git config user.email`. It does nothing if that exact line is already present, and it skips merge and squash messages. Without the hook, use `git commit -s`.

The sign-off must match the commit's author name and email. To fix the last commit: `git commit --amend --no-edit -s`. To fix a branch: `git rebase --signoff <base>`.

## Coding agents

An agent commits under the identity of the human directing it, so the sign-off is that human's. The human reviews the work and vouches for it. See [AGENTS.md](AGENTS.md).

## Data and weights

A contribution that adds a dataset, a teacher or a weight must state its licence and source. The rules are in [docs/release-manifest.md](docs/release-manifest.md#licence-rules). Never contribute a photo of a person without their written consent to its named use and licence.

## Adopters

Depend on published crates and packages. Do not vendor this repository as a git submodule or a git dependency.

## Developer Certificate of Origin

```
Developer Certificate of Origin
Version 1.1

Copyright (C) 2004, 2006 The Linux Foundation and its contributors.

Everyone is permitted to copy and distribute verbatim copies of this
license document, but changing it is not allowed.


Developer's Certificate of Origin 1.1

By making a contribution to this project, I certify that:

(a) The contribution was created in whole or in part by me and I
    have the right to submit it under the open source license
    indicated in the file; or

(b) The contribution is based upon previous work that, to the best
    of my knowledge, is covered under an appropriate open source
    license and I have the right under that license to submit that
    work with modifications, whether created in whole or in part
    by me, under the same open source license (unless I am
    permitted to submit under a different license), as indicated
    in the file; or

(c) The contribution was provided directly to me by some other
    person who certified (a), (b) or (c) and I have not modified
    it.

(d) I understand and agree that this project and the contribution
    are public and that a record of the contribution (including all
    personal information I submit with it, including my sign-off) is
    maintained indefinitely and may be redistributed consistent with
    this project or the open source license(s) involved.
```

## Licence

Contributions are accepted under [Apache-2.0](LICENSE), per its section 5.
