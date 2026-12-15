#!/bin/sh
# Downloads the public inputs that are not bundled (about 1.7 GB) into data/.
set -e
cd "$(dirname "$0")/data"
curl -fLO https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/de441_part-1.bsp
curl -fLO https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/de440s.bsp
curl -fLO https://hpiers.obspm.fr/eoppc/series/longterm/hmnao_a_2021.eop
curl -fLO https://hpiers.obspm.fr/eoppc/series/longterm/hmnao_a_2021.txt
curl -fLO https://eclipse.gsfc.nasa.gov/5MCSE/5MCSEcatalog.txt
shasum -a 256 -c ../data/SHA256SUMS
