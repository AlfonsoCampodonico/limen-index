# limen-index

The package index that `limen search` and `limen add` use by default. Each
`.toml` file at the top of this repository holds the versions of one package,
one `[[package]]` table per version:

```
[[package]]
name = "k8s"
git = "https://github.com/AlfonsoCampodonico/limen-k8s.git"
tag = "v0.1.0"
commit = "69e87c2160b47c5c6cb6537ee9dae8a1a294113e"
description = "Kubernetes v1.36 types: structs, constructors and API paths"
caps = []
```

Nothing is stored here but these pointers: `limen add` fetches the package
from its own repository, checks that the tag still points at `commit`, and
refuses it if the code takes a capability that `caps` does not list.

A package that is one directory of its repository has that after `git`, as
`dir = "packages/image"`. Adding one takes Limen 0.9.31 or later; an older
`limen add` says that the package does not check.

## Publishing a package

A package is a git repository, or one directory of it, with `NAME.lmn` at
its top and a `limen.toml` that names it:

```
[package]
name = "color"
description = "Colors for terminal output"
```

To publish a version:

1. Push the repository somewhere public, with that URL as its `origin` remote.
2. Commit everything, tag the commit and push the tag:
   `git tag v1.0.0 && git push origin v1.0.0`.
3. Run `limen index entry` in the package's directory. It checks the
   package and prints the entry for that tag, with the capabilities computed
   from the code.
4. Open a pull request here that adds the entry to `NAME.toml`: a new file
   for a new package, or a new `[[package]]` table at the end of the file for
   a new version. Don't edit an entry once it is merged.

CI runs `limen add NAME@TAG` for every entry, so a pull request whose entry
does not match its tag, or whose `caps` are short of what the code takes,
fails before review.

Don't move a published tag: `limen add` refuses a tag that no longer points
at the indexed commit. Tag a new version instead.

## Security problems

`limen audit` tells people whose program has a version of a package with a
known security problem, and which version to take instead; `limen add` warns
of them too. Both read the files in `advisories/`, one for each problem,
named after its `id`. They are in the first Limen after 0.9.32, and older
ones skip that directory.

```
[[advisory]]
id = "LIMEN-2027-0001"
package = "color"
affected = ["..<v1.2.1", "v2.0.0..<v2.0.3"]
severity = "high"
title = "Escape codes in a name reach the terminal"
url = "https://example.com/color/advisories/1"
```

- `id` is `LIMEN-`, the year and the next free number.
- `package` is a package of this index, whose versions `affected` names:
  `v1.0.0..<v1.2.1` from the first to before the second, which fixes it,
  `v1.0.0..=v1.2.0` up to and with the second, `v1.0.0..` every one since
  then, while nothing fixes it, or `v1.0.0` that one. Without the first
  version, as in `..<v1.2.1`, it is every one before.
- `severity` is `critical`, `high`, `medium` or `low`.
- `title` says in one line what can happen. `url`, which may be left out, is
  where to read more.

To report a problem, tell the package's author first, in private. Once a
version fixes it:

1. Publish that version, with its entry here (see above), so that
   `limen audit` can name it.
2. Open a pull request that adds the advisory as `advisories/ID.toml`. It is
   public from then on.

An advisory can be corrected later, for example when a version turns out to
have the problem too. CI checks its fields, and that its package is here.

## Using another index

`LIMEN_INDEX` overrides this one: a git URL, a directory of `.toml` files, or
one file.
