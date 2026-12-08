# =============================================================================
# 7005_ablacion.R  -  Experimento corto: que bloque de meses decide el resultado,
#                     y si 202106 es un mes excepcional.
# -----------------------------------------------------------------------------
# Usa el mismo dataset, la misma correccion de calidad, el mismo feature engineering
# y el mismo undersampling que BF_NUEVO.R, pero con hiperparametros FIJOS y chicos
# (sin busqueda bayesiana) y pocas semillas. No reemplaza al experimento largo:
# solo compara brazos entre si dentro de la misma configuracion.
#
# Cada corrida prueba UN mes de test. El entrenamiento termina dos meses antes
# (igual que el baseline: entrena hasta 202104 y mide en 202106).
#     MES_TEST=202106 Rscript 7005_ablacion.R     # el mes del experimento real
#     MES_TEST=202105 Rscript 7005_ablacion.R     # mes de contraste
#     MES_TEST=202104 Rscript 7005_ablacion.R     # mes de contraste
#
# Cuatro brazos, con los mismos datos y las mismas semillas:
#   uniforme   todos los meses pesan 1 (baseline)
#   drogaB     exponencial invertida del Grupo B: el peso se divide por 2 cada 6 meses
#   escalon    1 hasta 202009 y 0,16 desde 202010  (la hipotesis a validar)
#   control    0,16 en los primeros 7 meses de la ventana y 1 en el resto
#              (mismo "escalon" en el lugar equivocado: si este tambien gana,
#               el efecto no es del bloque 202010+ sino de tener pesos desparejos)
#
# Variables de entorno opcionales:
#   SEMILLAS  "571369,849571,355049,655531,700103"   (por defecto, las 5 de Rodrigo)
#   CONFIG    config del baseline, para dataset / undersampling / parametros fijos
#   SALIDA    carpeta de salida
#   ARBOLES / HOJAS / LR / HESS   configuracion rapida (por defecto 800 / 512 / 0,05 / 0,05)
# =============================================================================
suppressPackageStartupMessages({library(data.table); library(lightgbm); library(yaml)})
RNGkind("L'Ecuyer-CMRG"); options(scipen = 999)

MES_TEST <- as.integer(Sys.getenv("MES_TEST", "202106"))
SEMILLAS <- as.integer(strsplit(Sys.getenv("SEMILLAS", "571369,849571,355049,655531,700103"), ",")[[1]])
CONFIG   <- path.expand(Sys.getenv("CONFIG", "~/buckets/b1/config_nuevo.yaml"))
SIN_ROTAS <- Sys.getenv("SIN_ROTAS", "0") == "1"
# GRUPO: que subconjunto borrar. Las 10 variables no tienen todas el mismo problema.
#   1      quiebre limpio de regimen en 202010                                   (2,7% del modelo)
#   2      anomalia en 3 meses sueltos: 201907, 202009 y 202106 (el mes de test) (2,1%)
#   3      series ruidosas sin quiebre claro                                     (1,2%)
#   todos  las 10 juntas (por defecto)
GRUPO <- Sys.getenv("GRUPO", "todos")
BRAZOS   <- strsplit(Sys.getenv("BRAZOS", "uniforme,drogaB,escalon,control"), ",")[[1]]
SALIDA   <- path.expand(Sys.getenv("SALIDA", sprintf("~/buckets/b1/exp/colaborativos/ABL_%d%s", MES_TEST,
             if (SIN_ROTAS) paste0("_sinrotas", if (GRUPO == "todos") "" else GRUPO) else "")))
# Variables con quiebre de regimen en 202010 (saltan en % de ceros o se les desploman los valores).
# Con SIN_ROTAS=1 se borran del dataset ANTES del feature engineering, en todos los meses, junto con
# sus lags y deltas. Suman ~6% de la importancia del modelo.
GRUPOS <- list(
  "1" = c("internet", "tmobile_app", "cmobile_app_trx"),
  "2" = c("Visa_fultimo_cierre", "Master_fultimo_cierre"),
  "3" = c("Visa_mconsumosdolares", "Visa_mpagado", "mforex_sell", "cforex", "cforex_sell"))
GRUPOS[["todos"]] <- unlist(GRUPOS, use.names = FALSE)
stopifnot(GRUPO %in% names(GRUPOS))
ROTAS <- GRUPOS[[GRUPO]]
ARB <- as.integer(Sys.getenv("ARBOLES","800")); HOJ <- as.integer(Sys.getenv("HOJAS","512"))
LR  <- as.numeric(Sys.getenv("LR","0.05"));     HES <- as.numeric(Sys.getenv("HESS","0.05"))
# el config del baseline trae rutas relativas: se resuelven ANTES de cambiar de carpeta
cfg <- yaml::read_yaml(CONFIG, eval.expr = TRUE)
# DATASET= permite pasar el archivo a mano; si no, sale del config (ojo: puede ser una ruta relativa)
ARCH_ENV <- Sys.getenv("DATASET", "")
DATA_DIR <- if (ARCH_ENV == "") normalizePath(cfg$directorios$datasets, mustWork = TRUE) else dirname(normalizePath(ARCH_ENV, mustWork = TRUE))
dir.create(SALIDA, showWarnings = FALSE, recursive = TRUE); setwd(SALIDA)
cat("Carpeta de salida:", SALIDA, "\n")
UNDER    <- cfg$training$undersampling
EXCL     <- cfg$training$campos_excluidos
FIJOS    <- cfg$lgbm$fijos
cat("Mes de test:", MES_TEST, "| undersampling:", UNDER, "| semillas:", paste(SEMILLAS, collapse=", "), "\n")

# ---------------------------------------------------------------- ventana de entrenamiento
mes_menos <- function(m, k) { a <- m %/% 100; s <- m %% 100 - 1 - k; as.integer((a + floor(s/12))*100 + s %% 12 + 1) }
TODOS <- sort(unique(c(outer(2019:2021, 1:12, function(a,b) a*100+b))))
TRAIN <- TODOS[TODOS >= 201901 & TODOS <= mes_menos(MES_TEST, 2)]
cat("Entrena:", TRAIN[1], "a", TRAIN[length(TRAIN)], "(", length(TRAIN), "meses ) | mide en", MES_TEST, "\n")

# ---------------------------------------------------------------- datos (igual que BF_NUEVO)
arch <- if (ARCH_ENV != "") normalizePath(ARCH_ENV) else file.path(DATA_DIR, "competencia_02.csv")
if (!file.exists(arch)) arch <- file.path(DATA_DIR, "competencia_02_crudo.csv")
stopifnot(file.exists(arch))
cat("Dataset:", arch, "\n")
dataset <- fread(arch, stringsAsFactors = TRUE)
# Si el archivo es el crudo (sin clase_ternaria) la calculo igual que BF_NUEVO.R, celda 26,
# ANTES de recortar los meses: la clase de un mes necesita los dos meses siguientes.
if (!"clase_ternaria" %in% names(dataset)) {
  cat("El dataset no trae clase_ternaria: la calculo (igual que BF_NUEVO.R)\n")
  dsimple <- dataset[, list("pos" = .I, numero_de_cliente,
                            periodo0 = as.integer(foto_mes / 100) * 12 + foto_mes %% 100)]
  setorder(dsimple, numero_de_cliente, periodo0)
  periodo_ultimo <- dsimple[, max(periodo0)]
  periodo_anteultimo <- periodo_ultimo - 1
  dsimple[, c("periodo1", "periodo2") := shift(periodo0, n = 1:2, fill = NA, type = "lead"), numero_de_cliente]
  dsimple[periodo0 < periodo_anteultimo, clase_ternaria := "CONTINUA"]
  dsimple[periodo0 < periodo_ultimo & (is.na(periodo1) | periodo0 + 1 < periodo1), clase_ternaria := "BAJA+1"]
  dsimple[periodo0 < periodo_anteultimo & (periodo0 + 1 == periodo1) &
          (is.na(periodo2) | periodo0 + 2 < periodo2), clase_ternaria := "BAJA+2"]
  setorder(dsimple, pos)
  dataset[, clase_ternaria := dsimple$clase_ternaria]
  rm(dsimple); invisible(gc(verbose = FALSE))
  arch_ter <- file.path(DATA_DIR, "competencia_02.csv")
  if (!file.exists(arch_ter)) { fwrite(dataset, file = arch_ter, sep = ","); cat("Guardada:", arch_ter, "\n") }
}
dataset <- dataset[foto_mes <= MES_TEST]
stopifnot("clase_ternaria" %in% names(dataset), !anyNA(dataset$clase_ternaria))
print(dataset[, .N, by = clase_ternaria])
if (SIN_ROTAS) {
  hay <- intersect(ROTAS, names(dataset))
  cat("SIN_ROTAS grupo", GRUPO, ": borro", length(hay), "variables:", paste(hay, collapse=", "), "\n")
  stopifnot(length(hay) == length(ROTAS))
  dataset[, (hay) := NULL]
}
setorder(dataset, numero_de_cliente, foto_mes)

campos_dq <- setdiff(names(dataset), EXCL)
campos_dq <- campos_dq[sapply(dataset[, ..campos_dq], is.numeric)]
for (mes in sort(unique(dataset$foto_mes))) {
  filas <- which(dataset$foto_mes == mes)
  for (campo in campos_dq) {
    x <- dataset[[campo]][filas]
    if (!anyNA(x) && all(x == 0)) set(dataset, i = filas, j = campo, value = NA)
  }
}
dataset[, (paste0(campos_dq, "_lag1")) := shift(.SD, 1, NA, "lag"), by = numero_de_cliente, .SDcols = campos_dq]
dataset[, (paste0(campos_dq, "_lag2")) := shift(.SD, 2, NA, "lag"), by = numero_de_cliente, .SDcols = campos_dq]
for (campo in campos_dq) {
  dataset[, paste0(campo, "_delta1") := get(campo) - get(paste0(campo, "_lag1"))]
  dataset[, paste0(campo, "_delta2") := get(campo) - get(paste0(campo, "_lag2"))]
}
dataset[, clase01 := as.integer(clase_ternaria %in% c("BAJA+1", "BAJA+2"))]
dtrain_all <- dataset[foto_mes %in% TRAIN]
dfuture    <- dataset[foto_mes == MES_TEST]
rm(dataset); invisible(gc(full = TRUE, verbose = FALSE))
campos_buenos <- setdiff(names(dtrain_all), c("clase_ternaria", "clase01"))
cat("Filas de entrenamiento:", nrow(dtrain_all), "| columnas:", length(campos_buenos),
    "| filas de test:", nrow(dfuture), "| BAJA+2 en el test:", sum(dfuture$clase_ternaria == "BAJA+2"), "\n")

# ---------------------------------------------------------------- brazos
k <- seq_along(TRAIN) - 1
pesos_mes <- list(
  uniforme = setNames(rep(1, length(TRAIN)), TRAIN),
  drogaB   = setNames(0.5^(k/6), TRAIN),
  escalon  = setNames(ifelse(TRAIN < 202010, 1, 0.16), TRAIN),
  control  = setNames(ifelse(seq_along(TRAIN) <= 7, 0.16, 1), TRAIN)
)
stopifnot(all(BRAZOS %in% names(pesos_mes)))
pesos_mes <- pesos_mes[BRAZOS]
cat("Brazos:", paste(BRAZOS, collapse=", "), "\n")
tb_pesos <- rbindlist(lapply(names(pesos_mes), function(b)
  data.table(brazo = b, foto_mes = TRAIN, peso = as.numeric(pesos_mes[[b]]))))
fwrite(tb_pesos, "pesos_por_brazo.csv")
pw <- dcast(tb_pesos, foto_mes ~ brazo, value.var = "peso"); for (cc in names(pw)[-1]) set(pw, j = cc, value = round(pw[[cc]], 3)); print(pw)

X_future  <- data.matrix(dfuture[, campos_buenos, with = FALSE])
gan_cli   <- ifelse(dfuture$clase_ternaria == "BAJA+2", 1072500, -27500)
y_future  <- dfuture$clase01
VENT <- min(1001, 2*floor((length(gan_cli)-1)/2) + 1)   # 1001 como el baseline; menos solo si el mes es chico
if (VENT < 1001) cat("AVISO: mes de test con", length(gan_cli), "filas, suavizo con ventana", VENT, "\n")
CORTES <- c(9000, 10000, 11000, 12000, 13000, 14000)
CORTES <- CORTES[CORTES < length(gan_cli)]
if (!length(CORTES)) CORTES <- unique(round(length(gan_cli) * c(.05, .07, .09)))   # solo para datasets de prueba
CORTES <- CORTES[CORTES >= 1]
ganancia <- function(prob) {
  o <- order(-prob); ac <- cumsum(gan_cli[o])
  su <- frollmean(ac, n = VENT, align = "center", na.rm = TRUE)
  # ganancia tambien en cortes FIJOS: sirve para distinguir si un brazo ordena mejor
  # o solo mueve el optimo de envios (el maximo suavizado es un estadistico muy variable)
  list(gan = max(su, na.rm = TRUE), envios = which.max(su), fijos = as.list(setNames(ac[CORTES], paste0("gan_", CORTES))))
}
auc_rank <- function(y, p) { r <- frank(p, ties.method="average"); n1 <- sum(y==1); n0 <- sum(y==0)
  (sum(r[y==1]) - n1*(n1+1)/2) / (n1*n0) }

# ---------------------------------------------------------------- corridas
param_base <- modifyList(FIJOS, list(num_iterations = ARB, num_leaves = HOJ,
                                     learning_rate = LR, min_sum_hessian_in_leaf = HES, verbosity = -100))
cat("Parametros de LightGBM (fijos del baseline + configuracion rapida):\n"); str(param_base[order(names(param_base))])
cat("Si la ganancia del brazo uniforme queda MUY por debajo de la del baseline largo,\n",
    "la configuracion rapida es demasiado chica: subir ARBOLES y HOJAS y volver a correr.\n")
res <- list(); probs <- list(); t0 <- Sys.time()
for (sem in SEMILLAS) {
  set.seed(sem, kind = "L'Ecuyer-CMRG")
  azar <- runif(nrow(dtrain_all))
  usar <- azar <= UNDER | dtrain_all$clase_ternaria %in% c("BAJA+1", "BAJA+2")
  sub  <- dtrain_all[usar]
  Xs   <- data.matrix(sub[, campos_buenos, with = FALSE]); ys <- sub$clase01
  for (b in names(pesos_mes)) {
    w <- as.numeric(pesos_mes[[b]][as.character(sub$foto_mes)]); stopifnot(!anyNA(w)); w <- w / mean(w)
    p <- modifyList(param_base, list(seed = sem))
    m <- lgb.train(data = lgb.Dataset(Xs, label = ys, weight = w), param = p)
    pr <- predict(m, X_future); g <- ganancia(pr)
    probs[[paste(b, sem)]] <- pr
    res[[length(res)+1]] <- data.table(mes_test = MES_TEST, brazo = b, semilla = sem,
      ganancia = g$gan, envios = g$envios, auc = auc_rank(y_future, pr),
      as.data.table(g$fijos),
      filas = nrow(sub), ess = sum(w)^2/sum(w^2)/length(w),
      minutos = round(as.numeric(Sys.time()-t0, units="mins"), 1))
    cat(sprintf("%s  semilla %d  brazo %-9s  ganancia %7.1f M  envios %5d  auc %.4f  [%.0f min]\n",
        MES_TEST, sem, b, g$gan/1e6, g$envios, tail(res,1)[[1]]$auc, as.numeric(Sys.time()-t0, units="mins")))
    rm(m); invisible(gc(verbose = FALSE))
  }
  rm(sub, Xs); invisible(gc(verbose = FALSE))
  fwrite(rbindlist(res), "resultados_ablacion.csv")
}
R <- rbindlist(res)
ens <- rbindlist(lapply(names(pesos_mes), function(b) {
  pr <- rowMeans(do.call(cbind, probs[grep(paste0("^", b, " "), names(probs))])); g <- ganancia(pr)
  data.table(mes_test = MES_TEST, brazo = b, ganancia_ensamble = g$gan, envios = g$envios, auc = auc_rank(y_future, pr)) }))
fwrite(R, "resultados_ablacion.csv"); fwrite(ens, "resultados_ensamble.csv")
# guardo las predicciones: permite recalcular cualquier metrica despues sin volver a entrenar
saveRDS(list(probs = probs, clase = dfuture$clase_ternaria, cliente = dfuture$numero_de_cliente), "predicciones.rds")

cat("\n================ ", MES_TEST, " ================\n")
print(R[, list(ganancia_M = round(mean(ganancia)/1e6, 1), desvio_M = round(sd(ganancia)/1e6, 1),
               auc = round(mean(auc), 4), ESS = round(100*mean(ess))), by = brazo])
cat("\nGanancia media en cortes fijos (M), para ver si el brazo ordena mejor o solo mueve el optimo:\n")
print(R[, lapply(.SD, function(z) round(mean(z)/1e6, 1)), by = brazo, .SDcols = paste0("gan_", CORTES)])
if (nrow(R[brazo != "uniforme"])) {
  base <- R[brazo == "uniforme", list(semilla, base = ganancia)]
  cmp <- merge(R[brazo != "uniforme"], base, by = "semilla")[, dif := (ganancia - base)/1e6]
  cat("\nDiferencias contra uniforme, semilla por semilla (M):\n")
  print(dcast(cmp, semilla ~ brazo, value.var = "dif")[, lapply(.SD, function(z) if (is.numeric(z)) round(z,1) else z)])
  print(cmp[, list(mediana_dif_M = round(median(dif),1), gana_en = sum(dif > 0), de = .N), by = brazo])
}
cat("\nEnsamble de las", length(SEMILLAS), "semillas:\n"); print(ens[, list(brazo, ganancia_M = round(ganancia_ensamble/1e6,1), envios, auc = round(auc,4))])
cat("\nListo:", SALIDA, "\n")
