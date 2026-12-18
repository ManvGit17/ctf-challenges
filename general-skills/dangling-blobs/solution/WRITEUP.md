# Dangling Blobs: solve path

The history has one commit and nothing in it. Git can still hold objects that no commit, branch
or tag points to:

```bash
git fsck --unreachable --no-reflogs
```

That lists five blobs. Print each one:

```bash
git cat-file -p <hash>
```

Two are throwaway notes and three look like flags. Two of those are decoys written in plain
words. The real flag is the leetspeak one, the style used across this repo.
