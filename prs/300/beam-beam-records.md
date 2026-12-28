# BeamBeam records for OPALX PR 300

The [16 December 2026 snapshot](beam-beam-records-20261216.tar.gz) contains
17 files. It preserves the case and relative paths used by the BeamBeam notes,
including the updated handoff, four campaign and report files, and seven
diagnostic records. The [checksum list](beam-beam-records-20261216.sha256)
gives every filename and SHA-256 digest. The earlier 1 December snapshot
remains available [separately](local-records-readme.md).

## Restore and check

Run from the root of an `opalx-documents` checkout with Git LFS installed.
These commands create a new directory and verify the extracted files there.

```sh
git lfs pull --include="prs/300/beam-beam-records-20261216.tar.gz"
repo=$(pwd)
dest=$(mktemp -d)
tar -xzf "$repo/prs/300/beam-beam-records-20261216.tar.gz" -C "$dest"
(cd "$dest" && shasum -a 256 -c "$repo/prs/300/beam-beam-records-20261216.sha256")
printf '%s\n' "$dest/prs/300/README.md"
```

Start with the printed README path. To follow the relative links from a
BeamBeam source checkout, extract into a fresh `opalx-documents` directory
beside that checkout. Use the 16 December archive alone for this version.
It contains all 17 records and requires no overlay.

The [Merlin6 build evidence](merlin6-older-builds-20261216/readme.md)
has its own archive. The local sandbox backup stays outside this collection.
