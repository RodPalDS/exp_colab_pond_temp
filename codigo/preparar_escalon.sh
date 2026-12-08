#!/bin/bash
# =============================================================================
# preparar_escalon.sh - deja listo en esta VM el experimento "Escalon de regimen en 202010".
# Correr como ds, despues de alistar la VM:
#     sudo -u ds -H bash /home/ds/buckets/b1/preparar_escalon.sh
#
# Usa de la raiz del bucket:
#   BF_ESCALON.R   = BF_NUEVO.R + pesos por escalon (bloques marcados [EXPERIMENTO ESCALON])
#   correr_bfn.sh  = el lanzador del baseline, que se copia cambiando solo:
#                      BF_NUEVO.R -> BF_ESCALON.R  y  carpeta BFN_<semilla> -> ESC_<semilla>
# Genera en ~/expcolab/bfn/: BF_ESCALON.R y correr_escalon.sh
# =============================================================================
set -euo pipefail
SRC="$HOME/buckets/b1"
DST="$HOME/expcolab/bfn"
mkdir -p "$DST"
for f in BF_ESCALON.R BF_NUEVO.R correr_bfn.sh; do
  [ -f "$SRC/$f" ] || { echo "FALTA $SRC/$f"; exit 1; }
done
cp "$SRC/BF_ESCALON.R" "$DST/BF_ESCALON.R"

# lanzador: copia de correr_bfn.sh con el script y el prefijo de carpeta cambiados.
# BFN_CONFIG y BFN_REUSE_BO son variables que lee el script: se protegen para que no cambien de nombre.
sed -e 's/BFN_CONFIG/@@CFG@@/g' -e 's/BFN_REUSE_BO/@@REUSE@@/g' \
    -e 's/BF_NUEVO\.R/BF_ESCALON.R/g' -e 's/BFN_/ESC_/g' -e 's/correr_bfn/correr_escalon/g' \
    -e 's/@@CFG@@/BFN_CONFIG/g' -e 's/@@REUSE@@/BFN_REUSE_BO/g' "$SRC/correr_bfn.sh" > "$DST/correr_escalon.sh"
chmod +x "$DST/correr_escalon.sh"

echo; echo "== Cambios correr_bfn.sh -> correr_escalon.sh"; diff "$SRC/correr_bfn.sh" "$DST/correr_escalon.sh" || true
if grep -v -E "BFN_CONFIG|BFN_REUSE_BO" "$DST/correr_escalon.sh" | grep -q "BFN_"; then echo "ATENCION: quedo 'BFN_' en correr_escalon.sh"; exit 1; fi
grep -q "ESC_" "$DST/correr_escalon.sh" || { echo "ATENCION: correr_escalon.sh no menciona la carpeta ESC_: revisar como arma el nombre del experimento"; exit 1; }
if grep -q "BFN_CONFIG" "$SRC/correr_bfn.sh" && ! grep -q "BFN_CONFIG" "$DST/correr_escalon.sh"; then echo "ATENCION: correr_escalon.sh perdio BFN_CONFIG"; exit 1; fi

echo; echo "== Cambios BF_NUEVO.R -> BF_ESCALON.R (solo bloques [EXPERIMENTO ESCALON], encabezado y resumen)"
diff "$SRC/BF_NUEVO.R" "$DST/BF_ESCALON.R" | grep -c '^[<>]' | xargs echo "lineas distintas:"
Rscript --vanilla -e "invisible(parse(file = path.expand('$DST/BF_ESCALON.R'))); cat('BF_ESCALON.R: sintaxis OK\n')"

echo; echo "Listo. Lanzar con:"
echo "  tmux new -s bfn"
echo "  sudo -u ds -H bash -c 'bash ~/expcolab/bfn/correr_escalon.sh <semilla> 2>&1 | tee -a ~/expcolab/logs/vm.log'; sudo shutdown -h now"
