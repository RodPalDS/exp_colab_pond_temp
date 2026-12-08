#!/bin/bash
# =============================================================================
# preparar_tasa.sh - deja listo en esta VM el experimento "Tasa de bajas", armado sobre el BASELINE.
# Correr como ds, despues de alistar la VM:
#     sudo -u ds -H bash ~/buckets/b1/preparar_tasa.sh
#
# Usa de la raiz del bucket:
#   BF_TASA.R      = BF_NUEVO.R + pesos por tasa de bajas (bloques marcados [EXPERIMENTO TASA])
#   correr_bfn.sh  = el lanzador del baseline, que se copia cambiando solo:
#                      BF_NUEVO.R -> BF_TASA.R  y  carpeta BFN_<semilla> -> TAS_<semilla> (o TAA_<semilla>)
# Genera en ~/expcolab/bfn/:
#   BF_TASA.R, correr_tasa.sh (etapa 1, proporcional) y correr_tasa_amp.sh (etapa 2, amplificada).
# =============================================================================
set -euo pipefail
SRC="$HOME/buckets/b1"
DST="$HOME/expcolab/bfn"
mkdir -p "$DST"

for f in BF_TASA.R BF_NUEVO.R correr_bfn.sh; do
  [ -f "$SRC/$f" ] || { echo "FALTA $SRC/$f"; exit 1; }
done
cp "$SRC/BF_TASA.R" "$DST/BF_TASA.R"

# lanzadores: copia de correr_bfn.sh con el script y el prefijo de carpeta cambiados, y la etapa fijada
armar() {  # $1 etapa  $2 prefijo  $3 archivo
  # BFN_CONFIG y BFN_REUSE_BO son variables que lee el script: se protegen para que no cambien de nombre
  sed -e 's/BFN_CONFIG/@@CFG@@/g' -e 's/BFN_REUSE_BO/@@REUSE@@/g' \
      -e 's/BF_NUEVO\.R/BF_TASA.R/g' -e "s/BFN_/$2/g" -e 's/correr_bfn/correr_tasa/g' \
      -e 's/@@CFG@@/BFN_CONFIG/g' -e 's/@@REUSE@@/BFN_REUSE_BO/g' "$SRC/correr_bfn.sh" \
    | awk -v etapa="$1" 'NR==1 && /^#!/ {print; print "export TASA_ETAPA=" etapa; next} NR==1 {print "export TASA_ETAPA=" etapa} {print}' \
    > "$DST/$3"
  chmod +x "$DST/$3"
  echo; echo "== Cambios correr_bfn.sh -> $3"; diff "$SRC/correr_bfn.sh" "$DST/$3" || true
  if grep -v -E "BFN_CONFIG|BFN_REUSE_BO" "$DST/$3" | grep -q "BFN_"; then echo "ATENCION: en $3 quedo 'BFN_' (no deberia)"; exit 1; fi
  if grep -q "BFN_CONFIG" "$SRC/correr_bfn.sh" && ! grep -q "BFN_CONFIG" "$DST/$3"; then echo "ATENCION: $3 perdio BFN_CONFIG"; exit 1; fi
  grep -q "$2" "$DST/$3" || { echo "ATENCION: $3 no menciona la carpeta $2: revisar como arma el nombre del experimento"; exit 1; }
}
armar proporcional TAS_ correr_tasa.sh
armar amplificada  TAA_ correr_tasa_amp.sh

echo; echo "== Cambios BF_NUEVO.R -> BF_TASA.R (solo bloques [EXPERIMENTO TASA], encabezado y resumen)"
diff "$SRC/BF_NUEVO.R" "$DST/BF_TASA.R" | grep -c '^[<>]' | xargs echo "lineas distintas:"
Rscript --vanilla -e "invisible(parse(file = path.expand('$DST/BF_TASA.R'))); cat('BF_TASA.R: sintaxis OK\n')"

echo; echo "Listo. Etapa 1 (proporcional):"
echo "  tmux new -s bfn"
echo "  sudo -u ds -H bash -c 'bash ~/expcolab/bfn/correr_tasa.sh <semilla> 2>&1 | tee -a ~/expcolab/logs/vm.log'; sudo shutdown -h now"
echo "Etapa 2 (solo si la 1 gana): igual con correr_tasa_amp.sh"
