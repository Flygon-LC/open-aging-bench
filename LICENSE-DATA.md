# Licence for results and documents

Except where noted, the contents of `results/`, `notes/`, `tasks/*/README.md` and the other Markdown
documents in this repository are licensed under the
[Creative Commons Attribution 4.0 International licence (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).

Attribute as: "Open Aging Bench contributors (https://github.com/Flygon-LC/open-aging-bench)", and
name the contributor's GitHub handle when citing a specific entry.

Code (everything else, including `submissions/`) is licensed under Apache-2.0: see [LICENSE](LICENSE).
By opening a pull request you agree that your contribution is licensed under these terms.

## Third-party data

| File | Source | Licence |
|---|---|---|
| `data/eurostat/mx.csv.gz` | Eurostat, `demo_mlifetable` (see `data/SOURCES.json` for URL and retrieval date) | CC BY 4.0, © European Union, [Eurostat copyright policy](https://ec.europa.eu/eurostat/about-us/policies/copyright) |

The snapshot is a subset (death rates, two sexes, ages 0–84, 23 countries, 1995 onward) and is
otherwise unmodified.

| File | Source | Licence |
|---|---|---|
| `data/casella2019/counts.csv.gz`, `data/casella2019/samples.csv` | NCBI GEO [GSE130727](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE130727), Casella et al., Nucleic Acids Res. 47(14):7294–7305 (2019), [doi:10.1093/nar/gkz555](https://doi.org/10.1093/nar/gkz555); gene symbols from [HGNC](https://www.genenames.org/) | NCBI places no restrictions on the use or distribution of GEO data ([NCBI policies](https://www.ncbi.nlm.nih.gov/home/about/policies/)); cite the paper. HGNC data are CC0. |

The expression snapshot keeps the 12,409 protein-coding genes expressed in the control samples
(`scripts/snapshot_casella.py`); the read counts themselves are unmodified.
