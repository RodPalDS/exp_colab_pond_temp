# =============================================================================
# pesos_tasa.R  -  Experimento "Tasa de bajas": peso de cada mes de entrenamiento
# -----------------------------------------------------------------------------
# Hipotesis: en los meses con pocas bajas (2020) hay clientes que se comportan como futuras
# bajas pero quedan etiquetados CONTINUA, asi que sus etiquetas son menos confiables.
# Cada mes pesa segun su propia tasa de bajas. No usa nada de 202106.
#
#   tasa del mes = (BAJA+1 + BAJA+2) / clientes del mes        (meses 201901 a 202104)
#   Etapa 1 (proporcional): peso = tasa
#   Etapa 2 (amplificada):  peso = tasa^k, con k tal que el mes mas pesado pese lo mismo
#                           que en la Droga B del Grupo B respecto del menos pesado (0,5^(-27/6) ~ 22,6)
# BF_TASA.R reescala a promedio 1 sobre las filas que recibe (igual que la lineal).
#
# Se corre UNA vez:   sudo -u ds -H Rscript ~/buckets/b1/pesos_tasa.R
# Variables de entorno opcionales:
#   DATASET      dataset (por defecto busca competencia_02.csv y despues competencia_02_crudo.csv.gz
#                en ~/buckets/b1/datasets). Si no tiene clase_ternaria, la calcula por presencia
#                del cliente en los dos meses siguientes (misma definicion de la catedra).
#   SALIDA_TASA  carpeta de salida (por defecto ~/buckets/b1/exp/colaborativos/pesos_tasa)
# =============================================================================
suppressPackageStartupMessages(library(data.table))

TRAIN  <- c(201901:201912, 202001:202012, 202101:202104)
SALIDA <- path.expand(Sys.getenv("SALIDA_TASA", "~/buckets/b1/exp/colaborativos/pesos_tasa"))
RATIO_DROGA_B <- 0.5^(-(length(TRAIN) - 1) / 6)       # 201901 contra 202104 en la Droga B
dir.create(SALIDA, showWarnings = FALSE, recursive = TRUE)

DATASET <- Sys.getenv("DATASET", "")
if (DATASET == "") {
  cand <- path.expand(c("~/buckets/b1/datasets/competencia_02.csv",
                        "~/buckets/b1/datasets/competencia_02_crudo.csv.gz",
                        "~/buckets/b1/datasets/competencia_02_crudo.csv"))
  DATASET <- cand[file.exists(cand)][1]
  if (is.na(DATASET)) stop("No encuentro el dataset; defini DATASET=")
}
cat("Dataset:", DATASET, "\n")
cols <- names(fread(DATASET, nrows = 0))
usar <- intersect(c("numero_de_cliente", "foto_mes", "clase_ternaria"), cols)
d <- fread(DATASET, select = usar)

mes_sig <- function(m, k) { a <- m %/% 100; s <- m %% 100 - 1 + k; as.integer((a + s %/% 12) * 100 + s %% 12 + 1) }
if (!"clase_ternaria" %in% names(d)) {
  cat("El dataset no trae clase_ternaria: la calculo por presencia del cliente\n")
  presente <- unique(d[, list(numero_de_cliente, foto_mes)])
  presente[, esta := TRUE]
  sig1 <- data.table(numero_de_cliente = d$numero_de_cliente, foto_mes = mes_sig(d$foto_mes, 1))
  sig2 <- data.table(numero_de_cliente = d$numero_de_cliente, foto_mes = mes_sig(d$foto_mes, 2))
  en1 <- !is.na(presente[sig1, on = c("numero_de_cliente", "foto_mes"), esta, mult = "first"])
  en2 <- !is.na(presente[sig2, on = c("numero_de_cliente", "foto_mes"), esta, mult = "first"])
  d[, clase_ternaria := fifelse(!en1, "BAJA+1", fifelse(!en2, "BAJA+2", "CONTINUA"))]
}
d <- d[foto_mes %in% TRAIN]
stopifnot(all(TRAIN %in% d$foto_mes))

tb <- d[, list(clientes = .N, baja1 = sum(clase_ternaria == "BAJA+1"),
               baja2 = sum(clase_ternaria == "BAJA+2")), by = foto_mes][order(foto_mes)]
tb[, tasa_pct := 100 * (baja1 + baja2) / clientes]
k <- log(RATIO_DROGA_B) / log(max(tb$tasa_pct) / min(tb$tasa_pct))
tb[, peso_proporcional := tasa_pct]
tb[, peso_amplificado := tasa_pct^k]
# pesos ya normalizados a promedio 1 sobre las filas de cada mes (solo para mirar;
# BF_TASA.R vuelve a normalizar sobre las filas que recibe despues del undersampling)
tb[, prop_norm := peso_proporcional / weighted.mean(peso_proporcional, clientes)]
tb[, ampl_norm := peso_amplificado / weighted.mean(peso_amplificado, clientes)]
ess <- function(w, n) { ww <- rep(w, n); sum(ww)^2 / sum(ww^2) / length(ww) }
tb[, orden_tasa := frank(-tasa_pct, ties.method = "min")]
rho <- cor(tb$tasa_pct, seq_len(nrow(tb)), method = "spearman")

cat("\nTasa de bajas y pesos por mes:\n")
print(tb[, list(foto_mes, clientes, baja1, baja2, tasa_pct = round(tasa_pct, 3),
                prop_norm = round(prop_norm, 2), ampl_norm = round(ampl_norm, 2), orden_tasa)])
cat(sprintf("\nk de la etapa 2 = %.3f (mas pesado / menos pesado = %.1f, como la Droga B)\n", k, RATIO_DROGA_B))
cat(sprintf("ESS: proporcional %.0f%%, amplificada %.0f%%\n",
            100 * ess(tb$peso_proporcional, tb$clientes), 100 * ess(tb$peso_amplificado, tb$clientes)))
cat(sprintf("Spearman tasa vs fecha: %.2f\n", rho))

fwrite(tb, file.path(SALIDA, "tasa_por_mes.csv"))
fwrite(tb[, list(foto_mes, peso = peso_proporcional)], file.path(SALIDA, "pesos_tasa_proporcional.csv"))
fwrite(tb[, list(foto_mes, peso = peso_amplificado)],  file.path(SALIDA, "pesos_tasa_amplificada.csv"))
writeLines(c(paste("k", round(k, 4)), paste("spearman_fecha", round(rho, 4)),
             paste("ess_proporcional", round(ess(tb$peso_proporcional, tb$clientes), 4)),
             paste("ess_amplificada", round(ess(tb$peso_amplificado, tb$clientes), 4))),
           file.path(SALIDA, "resumen_pesos_tasa.txt"))
cat("\nListo:", SALIDA, "\n")
