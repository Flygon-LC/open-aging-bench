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

| `data/marthandan2016/counts.csv.gz`, `data/marthandan2016/samples.csv` | NCBI GEO [GSE63577](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE63577), Marthandan et al., PLoS One 11(5):e0154531 (2016) | NCBI places no restrictions on the use or distribution of GEO data; cite the paper. |
| `data/wechter2023/counts.csv.gz`, `data/wechter2023/samples.csv` | NCBI GEO [GSE226225](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE226225), Wechter et al., Aging 15:2824 (2023), CC BY | NCBI places no restrictions on the use or distribution of GEO data; cite the paper. Values are UMI counts summed over each sample's cells. |
| `data/samarani2018/counts.csv.gz`, `data/samarani2018/samples.csv` | NCBI GEO [GSE106928](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE106928), Samarani et al., FASEB J. 32:5685 (2018) | NCBI places no restrictions on the use or distribution of GEO data; cite the paper. Values are the deposited CPM. |
| `data/picard2014/counts.csv.gz`, `data/picard2014/samples.csv` | NCBI GEO [GSE56158](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE56158), Picard et al., PNAS 111:E4033 (2014) | NCBI places no restrictions on the use or distribution of GEO data; cite the paper. Values are the deposited RPKM per run. |
| `data/sturm2022-aging/counts.csv.gz`, `data/sturm2022-aging/samples.csv` | NCBI GEO [GSE179848](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE179848), Sturm et al., Sci. Data 9:751 (2022), CC BY 4.0 | As `data/sturm2022/`: untreated time courses, first three and last two time points. |
| `data/gill2022/counts.csv.gz`, `data/gill2022/samples.csv` | NCBI GEO [GSE165177](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE165177), Gill et al., eLife 11:e71624 (2022), CC BY | NCBI places no restrictions on the use or distribution of GEO data; cite the paper. Values are RPM recomputed from the authors' log2 RPM. |
| `data/sturm2022/counts.csv.gz`, `data/sturm2022/samples.csv` | NCBI GEO [GSE179848](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE179848), Sturm et al., Sci. Data 9:751 (2022), CC BY 4.0 | NCBI places no restrictions on the use or distribution of GEO data; cite the paper. Counts are the authors' length-scaled gene counts, rounded to 0.01. |

The expression snapshots keep protein-coding genes expressed in their control samples (`scripts/snapshot_*.py`).
In `data/casella2019/` that is 12,409 genes expressed in the control samples
(`scripts/snapshot_casella.py`); the read counts themselves are unmodified.
