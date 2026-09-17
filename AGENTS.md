# Agent instructions

## Branches

Each skill pack has its own branch.

Commit a change on the branch of the pack it touches.

| Branch        | Pack                    | Contents                                                                                  |
| ------------- | ----------------------- | ----------------------------------------------------------------------------------------- |
| `development` | `product-development/`  | Skills that turn requirements into scoped, prioritized plans and tickets.                 |
| `engineering` | `software-engineering/` | Skills that carry a plan to working code under Clean Architecture, with per-stack guides. |
| `employment`  | `employment/`           | Skills for the job search: building and reviewing a resume.                               |
| `master`      | All packs               | Release only: receives merges from the pack branches, never direct commits.               |

- One commit touches one pack. Split a change that spans packs across their branches.
- A change to the root `README.md` goes on the branch of the pack it describes.
- Merge a pack branch into `master` only when asked.

## Ignored files

The repo has no `.gitignore`. Local files, including agent tool folders and settings, are ignored through the global gitignore, `~/.gitignore_global` (set by `git config --global core.excludesFile`).

- Never commit an agent tool folder or its settings.
