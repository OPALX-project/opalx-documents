# OPALX PR 705 study records

The [4 December 2026 archive](ffa-studies-20261204.tar.gz) preserves 157
files in four original directories under `prs/705/`. The
[checksums](ffa-studies-20261204.sha256) also serve as the file list.

| Directory | Contents |
|---|---|
| `lumi-ffa10-20261204` | Ten-turn RF90 inputs, tune results and HIP reference-path checks |
| `migration-fence-20261204` | Particle migration changes, test variants and validation evidence |
| `scaling-20261204` | Matched short-window timing and diagnostic data for one and two GPU compute dies |
| `csns-paper-comparison-20261204` | Proposed CSNS-FFA comparison and its limitations |

From the repository root, extract to an empty directory and check the file
contents before using them.

```sh
git lfs pull --include="prs/705/ffa-studies-20261204.tar.gz"
repo=$(pwd)
dest=$(mktemp -d)
tar -xzf "$repo/prs/705/ffa-studies-20261204.tar.gz" -C "$dest"
(cd "$dest" && shasum -a 256 -c "$repo/prs/705/ffa-studies-20261204.sha256")
printf '%s\n' "$dest/prs/705"
```

The scripts and source copies describe historical runs. Consult the handoffs
for machine-specific paths, dependencies and measurement conditions.
The [Merlin6 evidence](merlin6-20261216/readme.md) is separate.
