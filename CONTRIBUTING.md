# Maintain the profile

The profile uses Python 3.12, uv and GitHub CLI. Run these commands from the repository root.

| Command | Result |
| --- | --- |
| `make setup` | Install locked Python dependencies. |
| `make generate` | Render the README and artwork from YAML and the checked-in public snapshots. |
| `make update` | Fetch fresh public GitHub snapshots and regenerate. Requires authenticated `gh` and network access. |
| `make preview` | Create the ignored `preview.html` for local browser review. |
| `make check` | Run tests, check local README references and SVGs, and compare the generated files with the working tree. |

Edit the biography, contact links and XP settings in `config/profile.yaml`, editorial ratings and branch stages in `config/skills.yaml`, and quests in `config/projects.yaml`. Check the link and source before promoting a quest or adding a contact channel. Keep any project details approved only for private use out of these files.

The statistics and Snake Actions run on separate daily schedules and can also be run manually from the default branch. They publish their own files using the repository-scoped workflow token. The public calendar comes from GitHub’s signed-out page, so the refresh aborts if GitHub changes the calendar markup or returns an incomplete range.
