# Contributing

Ocelia is at an early experimental stage. Issues, design discussion and native-language test queries are the most useful contributions now.

## Setup

You need Git 2.54 or newer and [mise](https://mise.jdx.dev). The repository uses the SHA-256 object format.

```sh
git clone https://github.com/visualcommons/ocelia.git
cd ocelia
mise install
```

`mise install` provides the tools and installs the git hooks ([hk.pkl](hk.pkl)). They add your sign-off to every commit, require a [Conventional Commits](https://www.conventionalcommits.org) message, and run the tests before a push.

Maintainers commit to `main`. Everyone else opens a pull request.

## Sign-off

Every commit carries a Developer Certificate of Origin sign-off that matches its author:

```
Signed-off-by: Your Name <you@example.org>
```

To fix the last commit: `git commit --amend --no-edit -s`. To fix a branch: `git rebase --signoff <base>`. CI checks pull requests and `main`.

A coding agent commits under the identity of the human directing it. Directing it is consent to the sign-off, and that human vouches for the work. See [AGENTS.md](AGENTS.md).

## Extending the repository

- **Teacher or dataset:** add an entry with its licence, source and revision to `experiments/Sources.pkl`. The schema refuses a licence that is not permitted.
- **Experiment:** copy the last `experiments/NNN-name/experiment.pkl`. Commit its context and method, run it, then commit the results, win or lose.
- **Language:** add a row to [docs/search-quality.md](docs/search-quality.md#languages) and a query set.
- **Crate:** add one when code needs it, not before.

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
