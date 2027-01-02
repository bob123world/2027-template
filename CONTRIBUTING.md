# Contributing

## Set up

You need Git, uv and just, plus Node, pnpm and Docker to test every project type.

```shell
just setup
just check
```

| Command | Use |
|---|---|
| `just test` | Generate all combinations and test updates. Takes about a minute. |
| `just test-projects` | Run the own checks of every generated project. Takes several minutes. Projects that passed are skipped until their files change, so you can stop and continue later. |
| `just check` | Lint this repository and run `just test` |
| `just try typescript full` | Generate one project in `tmp/`, to look at it |

## Change the template

- Files in `template/` end up in projects. Files ending in `.jinja` are filled in first.
- Put a condition in the file name when a file is not for every project: `{% if python %}…{% endif %}`. Use the
  short names from `copier.yml`. Long names break on Windows.
- Text that is needed twice goes in `includes/`.
- A file the user will make their own also belongs in the `_exclude` list in `copier.yml`. Updates skip it.
- Add new files to the expected lists in `tests/test_render.py`.

## Release

Copier uses Git tags to find the newest version. Until there is a tag, it uses the latest commit.

1. Update the versions: tools in `template/`, hooks and actions in `includes/versions.jinja`,
   `.pre-commit-config.yaml` and `.github/workflows/ci.yml`, and the image digests. Remove exceptions from
   `grype.yaml` that the new images no longer need.
2. Check the tool assumptions in `docs/assumptions.md` again. Agent tools change quickly.
3. Run `just check` and `just test-projects`.
4. Move the changes in `CHANGELOG.md` under the new version.
5. Merge to `main`, then tag and push: `git tag 2027.1.0` and `git push origin 2027.1.0`.

Version numbers are `YEAR.FEATURE.FIX`. Mention it in the changelog when an update needs manual work.
