# Local PR #300 records

Snapshot captured 2026-12-01 from `/Users/adelmann/git/opalx-documents/prs/300`. This adds 13 previously unpublished or updated files: 0 published directly and 13 preserved in `local-records-20261201.tar.gz`. Original filenames, file bytes and relative directories are retained inside the archive; identical contents use tar hard links. Existing published files are retained. The JSON index gives a SHA-256 and storage location for every pending file.

The snapshot includes historical source, inputs, scripts, discussions, numerical results and any nonignored build/cache evidence present in those records. Historical results and scripts have not been rerun or endorsed by this publication. Files already excluded by the checkout's Git ignore rules, such as logs and Python caches, are outside this snapshot.

After cloning, run `git lfs pull`. To restore the native study layouts, extract from the repository root into a fresh checkout or staging directory:

```sh
tar -xzf prs/300/local-records-20261201.tar.gz
```

The archive paths start with `prs/300/`; extraction restores their native case without changing the catalog's lowercase asset names. Restore records before running historical helpers which use their original relative paths. Local machine paths and external build/data dependencies in those helpers may require adjustment. Do not execute archived submission or publication scripts merely to inspect the snapshot.
