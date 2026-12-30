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

## Using another index

`LIMEN_INDEX` overrides this one: a git URL, a directory of `.toml` files, or
one file.
