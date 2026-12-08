# =============================================================================
# pesos_S.R  -  Experimento 2 (Similitud del estado, S): peso de cada mes de entrenamiento
# -----------------------------------------------------------------------------
# Se corre UNA sola vez, antes de lanzar las semillas. Escribe pesos_S.csv, que
# despues lee BF_SIMILITUD.R. No usa la clase: solo las variables de cada mes.
#
# Pasos:
#  1. Data quality igual que BF_nuevo: una variable toda en cero en un mes pasa a NA.
#  2. Perfil de cada mes por variable: percentiles 10/25/50/75/90 de los valores no nulos,
#     proporcion de ceros y proporcion de faltantes.
#  3. Montos (empiezan con m, Master_m, Visa_m; sin los "dolares") deflactados con un indice
#     comun: mediana, entre los montos siempre positivos, de la razon del p75 contra 202104.
#  4. Distancia de cada estadistico al mes de referencia, dividida por su desvio entre los
#     meses de entrenamiento y acotada en 5 desvios. Distancia de la variable = promedio.
#  5. Distancia del mes = promedio de las variables ponderado por su importancia en el
#     baseline (suma de la variable, sus lags y sus deltas; promedio de las corridas BFN_*).
#  6. Ranking: el mes mas parecido pesa 5 y el menos parecido 1, lineal en el rango
#     (empates con rango medio). BF_SIMILITUD.R reescala a promedio 1 sobre las filas.
#
# Variables de entorno (todas opcionales):
#   DATASET     archivo del dataset (por defecto busca competencia_02.csv y despues
#               competencia_02_crudo.csv.gz en ~/buckets/b1/datasets)
#   IMP_GLOB    patron de las importancias del baseline
#               (por defecto ~/buckets/b1/exp/colaborativos/BFN_*/feature_importance_promedio.csv)
#   REF_S       mes de referencia (por defecto 202106, el mes a predecir; se usan solo sus variables)
#   SALIDA_S    carpeta de salida (por defecto ~/buckets/b1/exp/colaborativos/pesos_S)
# =============================================================================
suppressPackageStartupMessages(library(data.table))

TRAIN  <- c(201901:201912, 202001:202012, 202101:202104)
REF    <- as.integer(Sys.getenv("REF_S", "202106"))
SALIDA <- path.expand(Sys.getenv("SALIDA_S", "~/buckets/b1/exp/colaborativos/pesos_S"))
IMP_GLOB <- path.expand(Sys.getenv("IMP_GLOB",
  "~/buckets/b1/exp/colaborativos/BFN_*/feature_importance_promedio.csv"))
CAP    <- 5
STATS  <- c("q10", "q25", "q50", "q75", "q90", "p_cero", "p_na")
QS     <- c("q10", "q25", "q50", "q75", "q90")
# Variables "reloj" (crecen solas con el tiempo) y las de cierre de tarjeta con ~69% de ceros
# en 201907, 202009 y 202106: se excluyen del perfil para no premiar parecidos espurios.
EXCL <- c("numero_de_cliente", "foto_mes", "clase_ternaria", "periodo0",
          "cliente_antiguedad", "cliente_edad", "Master_fechaalta", "Visa_fechaalta",
          "Master_Fvencimiento", "Visa_Fvencimiento", "Master_fultimo_cierre", "Visa_fultimo_cierre")

dir.create(SALIDA, showWarnings = FALSE, recursive = TRUE)
cat("Salida:", SALIDA, "\nReferencia:", REF, "\n")

# ---------------------------------------------------------------- importancia del baseline
archivos_imp <- Sys.glob(IMP_GLOB)
if (length(archivos_imp) == 0) stop("No encuentro importancias del baseline en ", IMP_GLOB)
lee_imp <- function(f) {
  t <- fread(f)
  col <- intersect(c("Gain_prom", "Gain", "Frequency_prom", "Frequency"), names(t))[1]
  if (is.na(col)) {
    num <- names(t)[sapply(t, is.numeric)]
    if (length(num) == 0) stop("Sin columna numerica en ", f)
    col <- num[1]
  }
  stopifnot("Feature" %in% names(t))
  t <- t[, list(Feature, imp = as.numeric(get(col)))]
  t[, imp := imp / sum(imp, na.rm = TRUE)]
  t[, archivo := f][, columna := col]
}
imp_todas <- rbindlist(lapply(archivos_imp, lee_imp))
cat("Importancias leidas:\n"); print(unique(imp_todas[, list(archivo, columna)]))
n_corridas <- length(archivos_imp)
imp_todas[, variable := sub("_(lag1|lag2|delta1|delta2)$", "", Feature)]
imp_var <- imp_todas[, list(importancia = sum(imp, na.rm = TRUE) / n_corridas), by = variable]
setorder(imp_var, -importancia)
fwrite(imp_var, file.path(SALIDA, "importancia_por_variable.csv"))

# ---------------------------------------------------------------- dataset
DATASET <- Sys.getenv("DATASET", "")
if (DATASET == "") {
  cand <- path.expand(c("~/buckets/b1/datasets/competencia_02.csv",
                        "~/buckets/b1/datasets/competencia_02_crudo.csv.gz",
                        "~/buckets/b1/datasets/competencia_02_crudo.csv"))
  DATASET <- cand[file.exists(cand)][1]
  if (is.na(DATASET)) stop("No encuentro el dataset; defini DATASET=")
}
cat("Dataset:", DATASET, "\n")
dataset <- fread(DATASET)
dataset <- dataset[foto_mes %in% c(TRAIN, REF)]
stopifnot(all(TRAIN %in% dataset$foto_mes), REF %in% dataset$foto_mes)
campos <- setdiff(names(dataset), EXCL)
campos <- campos[sapply(dataset[, ..campos], is.numeric)]
campos <- intersect(campos, imp_var[importancia > 0, variable])
cat("Variables en el perfil:", length(campos), "\n")

# ---------------------------------------------------------------- perfiles
perfil_var <- function(v) {
  dataset[, {
    x <- get(v)
    if (!anyNA(x) && all(x == 0)) x <- rep(NA_real_, .N)   # data quality como BF_nuevo
    nn <- x[!is.na(x)]
    q <- if (length(nn)) quantile(nn, c(.1, .25, .5, .75, .9), names = FALSE, type = 7) else rep(NA_real_, 5)
    list(variable = v, p_na = mean(is.na(x)), p_cero = sum(x == 0, na.rm = TRUE) / .N,
         q10 = q[1], q25 = q[2], q50 = q[3], q75 = q[4], q90 = q[5])
  }, by = foto_mes]
}
perfiles <- rbindlist(lapply(campos, perfil_var))   # p_cero y p_na sobre el total de filas del mes
fwrite(perfiles, file.path(SALIDA, "perfiles_crudos.csv"))

# ---------------------------------------------------------------- deflactar montos
montos <- campos[grepl("^(m|Master_m|Visa_m)", campos) & !grepl("dolares", campos)]
p75 <- dcast(perfiles[variable %in% montos], foto_mes ~ variable, value.var = "q75")
siempre_pos <- names(p75)[-1][sapply(p75[, -1], function(z) all(!is.na(z) & z > 0))]
base <- unlist(p75[foto_mes == 202104, ..siempre_pos])
razones <- sweep(as.matrix(p75[, ..siempre_pos]), 2, base, "/")
indice <- data.table(foto_mes = p75$foto_mes, indice = apply(razones, 1, median))
cat("Indice de montos con", length(siempre_pos), "variables\n"); print(indice)
fwrite(indice, file.path(SALIDA, "indice_montos.csv"))
perfiles <- merge(perfiles, indice, by = "foto_mes")
perfiles[variable %in% montos, (QS) := lapply(.SD, function(z) z / indice), .SDcols = QS]
perfiles[, indice := NULL]

# ---------------------------------------------------------------- distancias
largo <- melt(perfiles, id.vars = c("foto_mes", "variable"), measure.vars = STATS,
              variable.name = "stat", value.name = "valor")
sd_tr <- largo[foto_mes %in% TRAIN, list(sd = sd(valor, na.rm = TRUE)), by = list(variable, stat)]
ref   <- largo[foto_mes == REF, list(variable, stat, ref = valor)]
d <- merge(largo[foto_mes %in% TRAIN], ref, by = c("variable", "stat"))
d <- merge(d, sd_tr, by = c("variable", "stat"))
d[, dist := pmin(abs(valor - ref) / sd, CAP)]
d[!is.finite(dist), dist := NA_real_]           # sd 0 o estadistico faltante: no aporta
dvar <- d[, list(dist = mean(dist, na.rm = TRUE)), by = list(foto_mes, variable)]
dvar <- merge(dvar[is.finite(dist)], imp_var, by = "variable")
dvar[, peso_var := importancia / sum(importancia), by = foto_mes]
dvar[, aporte := dist * peso_var]
fwrite(dvar, file.path(SALIDA, "distancia_por_mes_y_variable.csv"))

tb <- dvar[, list(distancia = sum(aporte)), by = foto_mes][order(foto_mes)]
n <- nrow(tb)
tb[, rango := frank(distancia, ties.method = "average")]     # 1 = mas parecido
tb[, peso_1a5 := 1 + 4 * (n - rango) / (n - 1)]
tb[, peso_lineal := 1 + 4 * (seq_len(n) - 1) / (n - 1)]
top <- dvar[order(-aporte), list(variables_que_mas_alejan = paste(head(variable, 3), collapse = ", ")), by = foto_mes]
tb <- merge(tb, top, by = "foto_mes")
stopifnot(nrow(tb) == length(TRAIN), !anyNA(tb$peso_1a5))
rho <- cor(tb$peso_1a5, seq_len(n), method = "spearman")
cat("\nPesos S (referencia", REF, ") - Spearman con la fecha:", round(rho, 3), "\n")
print(tb[, list(foto_mes, distancia = round(distancia, 3), peso_1a5 = round(peso_1a5, 2),
                peso_lineal = round(peso_lineal, 2), variables_que_mas_alejan)])
fwrite(tb, file.path(SALIDA, "pesos_S.csv"))
writeLines(c(paste("referencia", REF), paste("spearman_fecha", round(rho, 4)),
             paste("corridas_importancia", n_corridas), paste("variables", length(campos))),
           file.path(SALIDA, "resumen_pesos_S.txt"))
cat("\nListo:", file.path(SALIDA, "pesos_S.csv"), "\n")
