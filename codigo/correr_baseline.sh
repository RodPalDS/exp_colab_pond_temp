#!/usr/bin/env bash
# Corre el baseline con Rscript (no hace falta Jupyter).
#   bash correr_baseline.sh check   -> solo revisa carpetas, dataset y paquetes de R
#   bash correr_baseline.sh         -> revisa y corre BASELINE_FINAL.R de punta a punta
# La salida completa queda en ../corrida.log si se lanza con "| tee ../corrida.log".
set -euo pipefail
cd "$(dirname "$0")"

# 1) archivos y carpetas que pide el config
test -f config.yaml       || { echo "Falta config.yaml"; exit 1; }
test -f BASELINE_FINAL.R  || { echo "Falta BASELINE_FINAL.R"; exit 1; }
test -d ../datasets       || { echo "Falta la carpeta ../datasets"; exit 1; }
test -d ../exp/           || { echo "Falta la carpeta ../exp"; exit 1; }
ls ../datasets/competencia_02*.csv >/dev/null 2>&1 || { echo "No hay competencia_02 en ../datasets"; exit 1; }
grep -q "571369" config.yaml || { echo "config.yaml no tiene tus semillas"; exit 1; }

# 2) paquetes de R: instala en la libreria personal los que falten
mkdir -p "$(Rscript -e 'cat(Sys.getenv("R_LIBS_USER"))')"
Rscript -e '
options(repos = c(CRAN = "https://cloud.r-project.org"))
.libPaths(c(Sys.getenv("R_LIBS_USER"), .libPaths()))
p <- c("data.table","R.utils","rlist","bbotk","mlr3","mlr3mbo","mlr3learners","DiceKriging","lightgbm","yaml","paradox")
falta <- p[!sapply(p, requireNamespace, quietly = TRUE)]
if (length(falta)) { cat("Instalando:", falta, "\n"); install.packages(falta, lib = Sys.getenv("R_LIBS_USER")) }
falta <- p[!sapply(p, requireNamespace, quietly = TRUE)]
if (length(falta)) stop("No se pudieron instalar: ", paste(falta, collapse = ", "))
cat("Paquetes OK | R", R.version.string, "| lightgbm", as.character(packageVersion("lightgbm")), "\n")
'

if [ "${1:-}" = "check" ]; then echo "CHECK OK: todo listo para correr"; exit 0; fi

# 3) corrida
echo "Inicio: $(date)"
Rscript BASELINE_FINAL.R
echo "Fin: $(date)"
