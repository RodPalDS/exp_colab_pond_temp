# Ejecutar desde la carpeta del paquete: Rscript verificar.R
for (archivo in c("BF_EXP.R", "BF_LOG.R")) {
  arbol <- parse(archivo)
  es_funcion <- vapply(arbol, function(e) is.call(e) && identical(e[[1]], as.name("<-")) && identical(e[[2]], as.name("calcular_pesos")), logical(1))
  stopifnot(sum(es_funcion) == 1L)
  tipo <- if (archivo == "BF_EXP.R") "exponencial" else "logaritmica"
  entorno <- new.env()
  entorno$PARAM <- list(train=1:28, ponderacion=list(tipo=tipo,peso_min=1,peso_max=5))
  eval(arbol[[which(es_funcion)]], envir=entorno)
  set.seed(123)
  antes <- .Random.seed
  meses <- rep(1:28, times=1:28)
  w <- entorno$calcular_pesos(meses)
  stopifnot(identical(antes,.Random.seed), all(is.finite(w)), all(w>0), abs(mean(w)-1)<1e-12)
  por_mes <- tapply(w,meses,mean)
  stopifnot(all(diff(por_mes)>0),abs(unname(por_mes[28]/por_mes[1])-5)<1e-12)
  entorno$PARAM$ponderacion$tipo <- "ninguna"
  stopifnot(all(entorno$calcular_pesos(meses)==1))
  cat(archivo, "sintaxis y pesos OK\n")
}
