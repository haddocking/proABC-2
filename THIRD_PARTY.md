# Third Party Software for proABC-2

proABC-2 depends on two third-party software, HMMER and IGBLAST. Here are the instructions to install them.

You must also define the system variables;

- `HMMER_PATH`
- `IGBLAST_PATH`
- `IGDATA`

## HMMER

Install HMMER from your package manager, for example `apt-get install hmmer`
(Debian/Ubuntu), `brew install hmmer` (macOS) or `conda install -c bioconda hmmer`,
and point `HMMER_PATH` to the folder that contains `hmmscan`:

```bash
export HMMER_PATH=$(dirname $(which hmmscan))
```

## IGBLAST

```bash
curl -fsSL https://ftp.ncbi.nih.gov/blast/executables/igblast/release/1.14.0/ncbi-igblast-1.14.0-x64-linux.tar.gz | tar -xz
export IGBLAST_PATH=`pwd`/ncbi-igblast-1.14.0/bin
export IGDATA=`pwd`/ncbi-igblast-1.14.0
```
