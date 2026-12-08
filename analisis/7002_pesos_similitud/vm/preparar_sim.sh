#!/bin/bash
# =============================================================================
# preparar_sim.sh - arma el Experimento 2 (Similitud S) en esta VM a partir del de la lineal.
# Correr como ds, DESPUES de alistar la VM y de haber generado pesos_S.csv con pesos_S.R:
#     sudo -u ds -H bash ~/buckets/b1/preparar_sim.sh
#
# Genera en ~/expcolab/bfn/:
#   BF_SIMILITUD.R        = BF_LINEAL.R con UN solo cambio: calcular_pesos() lee el peso de cada
#                           mes de pesos_S.csv (1 a 5) en vez de la recta, y reescala a promedio 1.
#   config_similitud.yaml = config_lineal.yaml con los nombres cambiados (lineal -> similitud).
#   correr_sim.sh         = correr_lin.sh guardando en exp/colaborativos/SIM_<semilla>/.
# Todo lo demas (undersampling, busqueda, 10 modelos finales, validacion y 202106 sin pesos)
# queda igual que en la lineal y el baseline.
# =============================================================================
set -euo pipefail
SRC="$HOME/buckets/b1"
DST="$HOME/expcolab/bfn"
PESOS="$SRC/exp/colaborativos/pesos_S/pesos_S.csv"
mkdir -p "$DST"

for f in BF_LINEAL.R config_lineal.yaml correr_lin.sh; do
  [ -f "$SRC/$f" ] || { echo "FALTA $SRC/$f"; exit 1; }
done
[ -f "$PESOS" ] || { echo "FALTA $PESOS: corre antes  Rscript ~/buckets/b1/pesos_S.R"; exit 1; }
echo "Pesos S que se van a usar:"; cat "$PESOS" | cut -d, -f1-4

# ---- BF_SIMILITUD.R: reemplazo de la funcion calcular_pesos (una sola, verificada)
SRC_R="$SRC/BF_LINEAL.R" DST_R="$DST/BF_SIMILITUD.R" PESOS="$PESOS" Rscript --vanilla - <<'EOF'
s <- readLines(Sys.getenv("SRC_R"))
i <- grep("^calcular_pesos <- function\\(", s)
if (length(i) != 1) stop("No encuentro UNA definicion de calcular_pesos en BF_LINEAL.R")
j <- i - 1 + which(s[i:length(s)] == "}")[1]
if (is.na(j) || !any(grepl("w / mean\\(w\\)", s[i:j]))) stop("La funcion calcular_pesos no tiene la forma esperada")
nueva <- c(
"# [EXPERIMENTO 2 - SIMILITUD S] Peso de cada mes segun su parecido con 202106 (pesos_S.R):",
"# el mes mas parecido pesa 5 y el menos parecido 1. Se reescala a promedio 1 sobre las filas",
"# recibidas, igual que la lineal. Se guarda una copia del archivo usado en la carpeta de la corrida.",
"calcular_pesos <- function(meses_fila, meses_train = PARAM$train) {",
sprintf("  archivo <- path.expand(Sys.getenv(\"PESOS_S\", \"%s\"))", Sys.getenv("PESOS")),
"  tb <- fread(archivo)",
"  if (!file.exists(\"pesos_S_usados.csv\")) file.copy(archivo, \"pesos_S_usados.csv\")",
"  w <- tb$peso_1a5[match(meses_fila, tb$foto_mes)]",
"  if (anyNA(w)) stop(\"Hay meses sin peso S: \", paste(unique(meses_fila[is.na(w)]), collapse = \", \"))",
"  w / mean(w)",
"}")
s <- c(s[seq_len(i - 1)], nueva, s[(j + 1):length(s)])
writeLines(s, Sys.getenv("DST_R"))
cat("BF_SIMILITUD.R creado: se reemplazaron las lineas", i, "a", j, "de BF_LINEAL.R\n")
EOF

# ---- config y lanzador: solo cambian nombres
sed -e 's/BF_LINEAL\.R/BF_SIMILITUD.R/g' -e 's/config_lineal\.yaml/config_similitud.yaml/g' \
    -e 's/LIN_/SIM_/g' -e 's/correr_lin/correr_sim/g' "$SRC/correr_lin.sh" > "$DST/correr_sim.sh"
sed -e 's/lineal/similitud/g' -e 's/LIN_/SIM_/g' "$SRC/config_lineal.yaml" > "$DST/config_similitud.yaml"
chmod +x "$DST/correr_sim.sh"

echo; echo "== Cambios BF_LINEAL.R -> BF_SIMILITUD.R"; diff "$SRC/BF_LINEAL.R" "$DST/BF_SIMILITUD.R" || true
echo; echo "== Cambios correr_lin.sh -> correr_sim.sh"; diff "$SRC/correr_lin.sh" "$DST/correr_sim.sh" || true
echo; echo "== Cambios config_lineal.yaml -> config_similitud.yaml"; diff "$SRC/config_lineal.yaml" "$DST/config_similitud.yaml" || true
echo; echo "== Restos de 'lineal' o 'LIN' en los archivos nuevos (deberia no haber nada importante):"
grep -n -i -E "lineal|\bLIN\b|LIN_" "$DST/correr_sim.sh" "$DST/config_similitud.yaml" || echo "  ninguno"
Rscript --vanilla -e 'invisible(parse(file = path.expand("~/expcolab/bfn/BF_SIMILITUD.R"))); cat("BF_SIMILITUD.R: sintaxis OK\n")'

# copia de lo generado al bucket, para dejar registro
cp "$DST/BF_SIMILITUD.R" "$DST/config_similitud.yaml" "$DST/correr_sim.sh" "$SRC/exp/colaborativos/pesos_S/"
echo; echo "Listo. Lanzar con:"
echo "  tmux new -s bfn"
echo "  sudo -u ds -H bash -c 'bash ~/expcolab/bfn/correr_sim.sh <semilla> 2>&1 | tee -a ~/expcolab/logs/vm.log'; sudo shutdown -h now"
