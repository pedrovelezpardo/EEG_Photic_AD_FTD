# Reanálisis con ds006036 1.1.0 y ds004504 1.0.9 (10-12-2026).
#
# Repite los modelos del artículo con la especificación de analysis_lme4.R (versión 1.0 del repositorio, etiqueta v1.0-submission) y de la auditoría
# del 13-11-2026, y agrega los supuestos del modelo y
# estimadores alternativos de varias escuelas, las sensibilidades, el control del alfa sin estímulo (B1), el
# pipeline sin ICA y sin la regla protectora (B2), el resultado por sexo y la gravedad.
#
# Uso, desde la raíz del repositorio:
#   Rscript reanalysis/03_modelos.R <carpeta con features_*.csv> <carpeta de resultados> \
#       > <carpeta de resultados>/salida_03_modelos.txt 2>&1
# La carpeta de entrada tiene features_fotica_ica_regla.csv (principal), features_fotica_minimo.csv,
# features_fotica_ica_sin_regla.csv, las seis variantes del protocolo (features_fotica_epoca_1s.csv, ...) y
# features_reposo_reposo.csv. Todas menos la principal son opcionales.
suppressPackageStartupMessages({
  library(lme4); library(lmerTest); library(emmeans); library(glmmTMB); library(clubSandwich)
  library(dplyr); library(tidyr); library(effectsize); library(car); library(sandwich); library(lmtest)
})
args <- commandArgs(trailingOnly = TRUE)
ENT <- args[1]; SAL <- args[2]
dir.create(SAL, recursive = TRUE, showWarnings = FALSE)
options(width = 200, warn = 1, digits = 4, dplyr.summarise.inform = FALSE)
emm_options(lmer.df = "satterthwaite", msg.interaction = FALSE)
set.seed(20261210)
guardar <- function(x, nombre) write.csv(as.data.frame(x), file.path(SAL, nombre), row.names = FALSE)
titulo <- function(...) cat("\n\n==========", ..., "\n")
leer <- function(nombre) { r <- file.path(ENT, nombre); if (file.exists(r)) read.csv(r, check.names = FALSE) else NULL }
CIFRAS <- list()
anotar <- function(clave, valor) CIFRAS[[clave]] <<- valor

prep <- function(d) {
  if ("excluido" %in% names(d)) d <- d[is.na(d$excluido) | d$excluido == "", ]
  d$group_label <- factor(c(A = "AD", C = "CN", F = "FTD")[d$group], levels = c("CN", "AD", "FTD"))
  d$sex_M <- as.numeric(d$sex == "M")
  d$sub_id <- factor(d$sub_id)
  ep <- grep("^(post|cent|front)_[0-9]+Hz_nep$", names(d), value = TRUE)
  d$n_epochs_total <- rowSums(d[, ep, drop = FALSE], na.rm = TRUE)
  d
}
FRECS <- c(5, 10, 15, 20)
# nep: épocas limpias de la región posterior en cada frecuencia. Es la covariable del protocolo (duración del segmento
# limpio, en épocas de 2 s) y la que usa la H1; se fijó como principal el 10-12-2026, antes de ver resultados con la 1.1.0.
# n_epochs_total, el total del participante sumado sobre las tres regiones y las cuatro frecuencias (la covariable del
# primer análisis), queda como sensibilidad (ix b).
largo <- function(d) {
  d %>% select(sub_id, group_label, age, sex_M, mmse, n_epochs_total, all_of(paste0("post_", FRECS, "Hz_di")),
               all_of(paste0("post_", FRECS, "Hz_nep"))) %>%
    pivot_longer(matches("^post_[0-9]+Hz_(di|nep)$"), names_to = c("freq_str", ".value"), names_pattern = "post_([0-9]+)Hz_(di|nep)") %>%
    mutate(freq_f = factor(as.numeric(freq_str), levels = FRECS)) %>%
    filter(!is.na(di))
}
# Contrastes de grupo en cada frecuencia (EA-CN, DFT-CN, EA-DFT) con BH sobre las cuatro frecuencias.
contrastes <- function(m, modelo, tipo = "response") {
  em <- emmeans(m, ~ group_label | freq_f)
  a <- as.data.frame(summary(contrast(em, method = "trt.vs.ctrl", ref = 1, adjust = "none"), infer = c(TRUE, TRUE), type = tipo))
  b <- as.data.frame(summary(pairs(em, adjust = "none"), infer = c(TRUE, TRUE), type = tipo))
  b <- b[grepl("^AD", b$contrast), ]
  normalizar(bind_rows(a, b), modelo)
}
normalizar <- function(d, modelo) {
  nm <- names(d)
  est <- intersect(c("estimate", "ratio"), nm)[1]
  li <- intersect(c("lower.CL", "asymp.LCL"), nm)[1]; ls <- intersect(c("upper.CL", "asymp.UCL"), nm)[1]
  out <- data.frame(modelo = modelo, contraste = as.character(d$contrast),
                    freq = if ("freq_f" %in% nm) as.character(d$freq_f) else "10",
                    estimacion = d[[est]], li = d[[li]], ls = d[[ls]], p = d$p.value)
  out %>% group_by(contraste) %>% mutate(p_BH = if (n() == 4) p.adjust(p, "BH") else NA_real_) %>% ungroup() %>% as.data.frame()
}
a10 <- function(x) x[x$freq == "10", ]

fot <- prep(leer("features_fotica_ica_regla.csv"))
rep <- leer("features_reposo_reposo.csv"); if (!is.null(rep)) rep <- prep(rep)
long <- largo(fot)

# 1. Muestra -------------------------------------------------------------------------------------------------
titulo("1. Muestra y calidad de los datos (ds006036, pipeline principal)")
t1 <- fot %>% group_by(group_label) %>% summarise(
  n = n(), mujeres = sum(sex == "F"), pct_mujeres = 100 * mean(sex == "F"),
  edad_media = mean(age), edad_de = sd(age), edad_mediana = median(age), edad_p25 = quantile(age, .25), edad_p75 = quantile(age, .75),
  mmse_media = mean(mmse), mmse_de = sd(mmse), mmse_mediana = median(mmse), mmse_p25 = quantile(mmse, .25), mmse_p75 = quantile(mmse, .75),
  canales_malos_media = mean(n_bad_ch), canales_malos_de = sd(n_bad_ch), ica_quitados_media = mean(n_ica_excl),
  ica_quitados_de = sd(n_ica_excl), duracion_min = mean(dur_s) / 60)
print(as.data.frame(t1)); guardar(t1, "tabla1_muestra.csv")
kw_edad <- kruskal.test(age ~ group_label, data = fot); print(kw_edad)
chi_sexo <- chisq.test(table(fot$group_label, fot$sex)); print(chi_sexo)
cat("Canales malos por grupo (Kruskal-Wallis): p =", kruskal.test(n_bad_ch ~ group_label, fot)$p.value,
    "| componentes ICA quitados: p =", kruskal.test(n_ica_excl ~ group_label, fot)$p.value, "\n")
cat("Global: canales malos", mean(fot$n_bad_ch), "+/-", sd(fot$n_bad_ch), "| ICA quitados", mean(fot$n_ica_excl), "+/-", sd(fot$n_ica_excl), "\n")
if ("n_ica_cand" %in% names(fot)) cat("Componentes conservados por la regla protectora: media", mean(fot$n_ica_cand - fot$n_ica_excl),
                                     "| sujetos con al menos uno:", sum(fot$n_ica_cand > fot$n_ica_excl), "\n")
anotar("n_total", nrow(fot)); for (g in levels(fot$group_label)) anotar(paste0("n_", g), sum(fot$group_label == g))
anotar("kw_edad_H", unname(kw_edad$statistic)); anotar("kw_edad_p", kw_edad$p.value)
anotar("chi_sexo", unname(chi_sexo$statistic)); anotar("chi_sexo_p", chi_sexo$p.value)
ep <- fot %>% select(group_label, all_of(paste0("post_", FRECS, "Hz_nep"))) %>% pivot_longer(-group_label) %>%
  group_by(name, group_label) %>% summarise(con_datos = sum(!is.na(value)), mediana = median(value, na.rm = TRUE),
  p25 = quantile(value, .25, na.rm = TRUE), p75 = quantile(value, .75, na.rm = TRUE), minimo = min(value, na.rm = TRUE),
  maximo = max(value, na.rm = TRUE), con_2_o_mas = sum(value >= 2, na.rm = TRUE))
cat("\nÉpocas limpias de 2 s por bloque (región posterior)\n"); print(as.data.frame(ep)); guardar(ep, "tablaS1_epocas.csv")

# 2. Descriptivos del índice ---------------------------------------------------------------------------------
titulo("2. Índice de arrastre por grupo y frecuencia")
desc <- long %>% group_by(freq_f, group_label) %>% summarise(n = n(), media = mean(di), de = sd(di), mediana = median(di),
  p25 = quantile(di, .25), p75 = quantile(di, .75), media_geom = exp(mean(log(di))))
print(as.data.frame(desc)); guardar(desc, "descriptivos_indice.csv")
for (g in c("CN", "AD", "FTD")) { x <- desc[desc$freq_f == "10" & desc$group_label == g, ]
  anotar(paste0("di10_media_", g), x$media); anotar(paste0("di10_de_", g), x$de); anotar(paste0("di10_mediana_", g), x$mediana)
  anotar(paste0("di10_p25_", g), x$p25); anotar(paste0("di10_p75_", g), x$p75) }

# 3. Modelo especificado en el protocolo --------------------------------------------------------------------
titulo("3. Modelo mixto especificado: di ~ grupo * frecuencia + edad + sexo + épocas + (1 | sujeto)")
f_prim <- di ~ group_label * freq_f + age + sex_M + nep + (1 | sub_id)
m_raw <- lmer(f_prim, data = long, REML = TRUE)
cat("Observaciones:", nobs(m_raw), "| sujetos:", length(unique(long$sub_id)), "\n")
av <- anova(m_raw, type = 3); print(av)
anotar("F_interaccion", av["group_label:freq_f", "F value"]); anotar("F_interaccion_df1", av["group_label:freq_f", "NumDF"])
anotar("F_interaccion_df2", av["group_label:freq_f", "DenDF"]); anotar("F_interaccion_p", av["group_label:freq_f", "Pr(>F)"])
anotar("F_frecuencia", av["freq_f", "F value"]); anotar("F_frecuencia_df2", av["freq_f", "DenDF"]); anotar("F_frecuencia_p", av["freq_f", "Pr(>F)"])
c_raw <- contrastes(m_raw, "LMM, escala original")
print(c_raw); guardar(c_raw, "contrastes_modelo_especificado.csv")
print(effectsize::eta_squared(m_raw, partial = TRUE, ci = 0.95))
cat("\nMedias marginales a 10 Hz\n"); print(as.data.frame(emmeans(m_raw, ~ group_label | freq_f)) %>% filter(freq_f == "10"))

# 4. Supuestos -----------------------------------------------------------------------------------------------
titulo("4. Supuestos del modelo especificado y de la escala logarítmica")
diag_resid <- function(r, g, nombre) {
  sw <- shapiro.test(r); sk <- mean((r - mean(r))^3) / sd(r)^3; ku <- mean((r - mean(r))^4) / sd(r)^4 - 3
  sdg <- tapply(r, g, sd)
  data.frame(modelo = nombre, shapiro_W = unname(sw$statistic), shapiro_p = sw$p.value, asimetria = sk, curtosis_exceso = ku,
             levene_p = car::leveneTest(r ~ g)$`Pr(>F)`[1], fligner_p = fligner.test(r ~ g)$p.value,
             de_CN = unname(sdg["CN"]), de_AD = unname(sdg["AD"]), de_FTD = unname(sdg["FTD"]), razon_de = max(sdg) / min(sdg))
}
m_log <- lmer(log(di) ~ group_label * freq_f + age + sex_M + nep + (1 | sub_id), data = long, REML = TRUE)
av_log <- anova(m_log, type = 3); cat("\nANOVA de tipo III del modelo en escala log\n"); print(av_log)
for (t in c("group_label:freq_f", "freq_f", "group_label")) {
  k <- c("group_label:freq_f" = "interaccion", freq_f = "frecuencia", group_label = "grupo")[[t]]
  anotar(paste0("Flog_", k), av_log[t, "F value"]); anotar(paste0("Flog_", k, "_df1"), av_log[t, "NumDF"])
  anotar(paste0("Flog_", k, "_df2"), av_log[t, "DenDF"]); anotar(paste0("Flog_", k, "_p"), av_log[t, "Pr(>F)"]) }
supuestos <- rbind(diag_resid(residuals(m_raw), long$group_label, "LMM escala original"),
                   diag_resid(residuals(m_log), long$group_label, "LMM escala log"),
                   diag_resid(unlist(ranef(m_raw)$sub_id), fot$group_label[match(rownames(ranef(m_raw)$sub_id), fot$sub_id)], "interceptos aleatorios, original"),
                   diag_resid(unlist(ranef(m_log)$sub_id), fot$group_label[match(rownames(ranef(m_log)$sub_id), fot$sub_id)], "interceptos aleatorios, log"))
print(supuestos); guardar(supuestos, "supuestos.csv")
for (esc in c("original", "log")) {
  y <- if (esc == "log") quote(log(di)) else quote(di)
  f <- as.formula(bquote(.(y) ~ group_label * freq_f + age + sex_M + nep))
  h0 <- nlme::lme(f, random = ~ 1 | sub_id, data = long, method = "REML")
  h1 <- nlme::lme(f, random = ~ 1 | sub_id, data = long, method = "REML", weights = nlme::varIdent(form = ~ 1 | group_label))
  rv <- anova(h0, h1); cat("\nRazón de verosimilitudes, varianza residual por grupo, escala", esc, "\n"); print(rv)
  anotar(paste0("varident_", esc, "_L"), rv$L.Ratio[2]); anotar(paste0("varident_", esc, "_p"), rv$`p-value`[2])
  cat("Razones de DE residual estimadas (CN = 1):\n"); print(coef(h1$modelStruct$varStruct, unconstrained = FALSE))
}
m_gam <- glmmTMB(di ~ group_label * freq_f + age + sex_M + nep + (1 | sub_id), family = Gamma(link = "log"),
                 dispformula = ~ group_label, data = long)
sim <- DHARMa::simulateResiduals(m_gam, n = 1000, seed = 20261210)
cat("\nGLMM gamma con dispersión por grupo, residuos simulados (DHARMa): uniformidad p =", DHARMa::testUniformity(sim, plot = FALSE)$p.value,
    "| dispersión p =", DHARMa::testDispersion(sim, plot = FALSE)$p.value, "| valores extremos p =", DHARMa::testOutliers(sim, plot = FALSE)$p.value, "\n")
cat("AIC (no comparable entre escalas sin corregir por el jacobiano): LMM original", AIC(m_raw), "| LMM log + jacobiano",
    AIC(m_log) + 2 * sum(log(long$di)), "| GLMM gamma", AIC(m_gam), "\n")

# 5. Estimadores alternativos a 10 Hz ------------------------------------------------------------------------
titulo("5. Contraste de grupos a 10 Hz con estimadores de varias escuelas")
alt <- list(a10(c_raw))
h1o <- nlme::lme(di ~ group_label * freq_f + age + sex_M + nep, random = ~ 1 | sub_id, data = long, method = "REML",
                 weights = nlme::varIdent(form = ~ 1 | group_label))
alt[[length(alt) + 1]] <- a10(contrastes(h1o, "LMM original con varianza por grupo (nlme varIdent)"))
cr2 <- function(m, nombre) {
  b <- fixef(m); L <- list()
  for (g in c("AD", "FTD")) { v <- setNames(rep(0, length(b)), names(b)); v[paste0("group_label", g)] <- 1
    v[paste0("group_label", g, ":freq_f10")] <- 1; L[[paste(g, "- CN")]] <- v }
  L[["AD - FTD"]] <- L[["AD - CN"]] - L[["FTD - CN"]]
  lc <- as.data.frame(clubSandwich::linear_contrast(m, vcov = "CR2", contrasts = do.call(rbind, L)))
  data.frame(modelo = nombre, contraste = names(L), freq = "10", estimacion = lc$Est, li = lc$CI_L, ls = lc$CI_U,
             p = 2 * pt(-abs(lc$Est / lc$SE), lc$df), p_BH = NA)
}
alt[[length(alt) + 1]] <- cr2(m_raw, "LMM original con EE robustos por sujeto (CR2, Satterthwaite)")
c_log <- contrastes(m_log, "LMM escala log (razón de medias geométricas)")
mm_log <- as.data.frame(summary(emmeans(m_log, ~ group_label | freq_f), type = "response"))
names(mm_log)[names(mm_log) %in% c("response", "lower.CL", "upper.CL")] <- c("media_geom", "li", "ls")
guardar(mm_log, "medias_marginales_log.csv")   # para la figura 1
alt[[length(alt) + 1]] <- a10(c_log)
h1l <- nlme::lme(log(di) ~ group_label * freq_f + age + sex_M + nep, random = ~ 1 | sub_id, data = long, method = "REML",
                 weights = nlme::varIdent(form = ~ 1 | group_label))
alt[[length(alt) + 1]] <- a10(contrastes(h1l, "LMM escala log con varianza por grupo"))
c_gam <- contrastes(m_gam, "GLMM gamma, enlace log, dispersión por grupo (razón de medias)")
alt[[length(alt) + 1]] <- a10(c_gam)
d10 <- fot %>% filter(!is.na(post_10Hz_di))
mediana_rq <- function(ref) {
  d <- d10; d$group_label <- relevel(d$group_label, ref)
  s <- summary(quantreg::rq(post_10Hz_di ~ group_label + age + sex_M + post_10Hz_nep, tau = 0.5, data = d), se = "boot", R = 2000)
  co <- as.data.frame(s$coefficients); co$term <- rownames(co); co[grepl("^group_label", co$term), ]
}
r_cn <- mediana_rq("CN"); r_ftd <- mediana_rq("FTD")
qr <- rbind(r_cn, r_ftd[r_ftd$term == "group_labelAD", ])
alt[[length(alt) + 1]] <- data.frame(modelo = "Regresión de la mediana (cuantil 0,5, EE por bootstrap)",
  contraste = c("AD - CN", "FTD - CN", "AD - FTD"), freq = "10", estimacion = qr$Value, li = qr$Value - 1.96 * qr$`Std. Error`,
  ls = qr$Value + 1.96 * qr$`Std. Error`, p = qr$`Pr(>|t|)`, p_BH = NA)
freedman_lane <- function(y, d, B = 10000) {
  Xr <- model.matrix(~ age + sex_M + post_10Hz_nep, d); Xf <- model.matrix(~ group_label + age + sex_M + post_10Hz_nep, d)
  ajuste <- lm.fit(Xr, y); yr <- ajuste$fitted.values; er <- ajuste$residuals
  tstat <- function(yy) { f <- lm.fit(Xf, yy); s2 <- sum(f$residuals^2) / (nrow(Xf) - ncol(Xf)); V <- s2 * chol2inv(f$qr$qr)
    L <- rbind(c(0, 1, 0, 0, 0, 0), c(0, 0, 1, 0, 0, 0), c(0, 1, -1, 0, 0, 0)); est <- L %*% f$coefficients
    as.vector(est / sqrt(diag(L %*% V %*% t(L)))) }
  obs <- tstat(y); nul <- replicate(B, tstat(yr + er[sample.int(length(er))]))
  list(obs = obs, p = sapply(1:3, function(i) (sum(abs(nul[i, ]) >= abs(obs[i])) + 1) / (B + 1)))
}
for (esc in c("original", "log")) {
  y <- if (esc == "log") log(d10$post_10Hz_di) else d10$post_10Hz_di
  fl <- freedman_lane(y, d10)
  alt[[length(alt) + 1]] <- data.frame(modelo = paste0("Permutación de Freedman-Lane, OLS a 10 Hz, escala ", esc, " (10 000 permutaciones)"),
    contraste = c("AD - CN", "FTD - CN", "AD - FTD"), freq = "10", estimacion = NA, li = NA, ls = NA, p = fl$p, p_BH = NA)
}
kw <- kruskal.test(post_10Hz_di ~ group_label, d10)
hl <- function(a, b) { w <- wilcox.test(d10$post_10Hz_di[d10$group_label == a], d10$post_10Hz_di[d10$group_label == b], conf.int = TRUE, exact = FALSE)
  c(w$estimate, w$conf.int, w$p.value) }
hls <- rbind(hl("AD", "CN"), hl("FTD", "CN"), hl("AD", "FTD"))
alt[[length(alt) + 1]] <- data.frame(modelo = sprintf("Rangos: Kruskal-Wallis H = %.2f, p = %.4f; Mann-Whitney con Hodges-Lehmann, p con Bonferroni (x3)", kw$statistic, kw$p.value),
  contraste = c("AD - CN", "FTD - CN", "AD - FTD"), freq = "10", estimacion = hls[, 1], li = hls[, 2], ls = hls[, 3], p = pmin(1, 3 * hls[, 4]), p_BH = NA)
alt <- bind_rows(alt); print(alt, row.names = FALSE); guardar(alt, "estimadores_alternativos_10Hz.csv")
anotar("kw10_H", unname(kw$statistic)); anotar("kw10_p", kw$p.value)
cat("\nContrastes del LMM en escala log en las cuatro frecuencias (razones):\n"); print(c_log, row.names = FALSE); guardar(c_log, "contrastes_modelo_log.csv")
cat("\nContrastes del GLMM gamma en las cuatro frecuencias (razones):\n"); print(c_gam, row.names = FALSE); guardar(c_gam, "contrastes_glmm_gamma.csv")
print(car::Anova(m_gam, type = 3))
print(anova(m_log, type = 3))

# 6. Sensibilidades ------------------------------------------------------------------------------------------
titulo("6. Sensibilidades del contraste a 10 Hz (LMM en escala original y en escala log)")
sens_uno <- function(d, etiqueta, covs = "age + sex_M + nep", transf = c("di", "log(di)")) {
  out <- list()
  for (y in transf) {
    f <- as.formula(paste(y, "~ group_label * freq_f +", covs, "+ (1 | sub_id)"))
    m <- tryCatch(lmer(f, data = d, REML = TRUE), error = function(e) NULL)
    if (is.null(m)) next
    out[[y]] <- a10(contrastes(m, paste0(etiqueta, " [", y, "]")))
  }
  r <- bind_rows(out); r$n_sujetos <- length(unique(d$sub_id)); r
}
S <- list()
S[[1]] <- sens_uno(long, "(0) Principal")
S[[2]] <- sens_uno(largo(fot %>% filter(!(group_label == "AD" & age < 55))), "(i) sin EA menores de 55 años")
S[[3]] <- sens_uno(largo(fot %>% filter(!(group_label == "FTD" & age < 55))), "(ii) sin DFT menores de 55 años")
S[[4]] <- sens_uno(largo(fot %>% filter(!(group_label == "AD" & mmse < 10))), "(iii) sin EA con MMSE < 10")
S[[5]] <- sens_uno(largo(fot %>% filter(sex_M == 1)), "(iv) solo hombres", covs = "age + nep")
S[[6]] <- sens_uno(largo(fot %>% filter(sex_M == 0)), "(v) solo mujeres", covs = "age + nep")
S[[7]] <- sens_uno(largo(fot %>% filter(n_bad_ch <= 3)), "(vi) 3 o menos canales interpolados")
S[[8]] <- sens_uno(largo(fot %>% filter(n_ica_excl <= 10)), "(vii) 10 o menos componentes ICA quitados")
for (v in c("minimo", "ica_sin_regla")) {
  x <- leer(paste0("features_fotica_", v, ".csv"))
  if (is.null(x)) next
  x <- prep(x); xs <- x %>% filter(sub_id %in% fot$sub_id)
  S[[length(S) + 1]] <- sens_uno(largo(xs), paste0("(viii) pipeline ", v, ", mismos sujetos que el principal"))
  S[[length(S) + 1]] <- sens_uno(largo(x), paste0("(viii) pipeline ", v, ", todos los sujetos con datos"))
}
S[[length(S) + 1]] <- sens_uno(long, "(ix) sin el número de épocas como covariable", covs = "age + sex_M")
S[[length(S) + 1]] <- sens_uno(long, "(ix b) covariable del primer análisis: total de épocas limpias del participante", covs = "age + sex_M + n_epochs_total")
lw <- long %>% group_by(freq_f) %>% mutate(di_win = pmin(pmax(di, quantile(di, .05)), quantile(di, .95)), di_log1p = log1p(di)) %>% ungroup()
S[[length(S) + 1]] <- sens_uno(lw, "(x) log(1 + DI) y winsorización 5/95", transf = c("di_log1p", "di_win"))
# Sensibilidades del protocolo (03_protocolo_metodologico.md, secciones 3, 4 y 8) que el manuscrito no reportó.
S[[length(S) + 1]] <- sens_uno(largo(fot %>% filter(!(group_label == "FTD" & age < 50))), "(xi) sin DFT menores de 50 años (umbral del protocolo)")
# Los conteos se hacen entre los participantes con índice en al menos una frecuencia (los del modelo): un registro
# sin trenes de estimulación (sub-086 en la 1.1.0) no tiene datos parciales ni falla una regla de retención.
con_di <- rowSums(!is.na(fot[, paste0("post_", FRECS, "Hz_di")])) > 0
anotar("n_parciales", sum(!complete.cases(fot[con_di, paste0("post_", FRECS, "Hz_di")])))
S[[length(S) + 1]] <- sens_uno(largo(fot %>% filter(if_all(all_of(paste0("post_", FRECS, "Hz_di")), ~ !is.na(.x)))),
                               "(xii) solo sujetos con índice en las cuatro frecuencias (protocolo, 8.9)")
if (all(paste0("post_", FRECS, "Hz_nep_total") %in% names(fot))) {
  fr <- fot; fallas <- 0
  for (f in FRECS) {
    nep <- fot[[paste0("post_", f, "Hz_nep")]]; tot <- fot[[paste0("post_", f, "Hz_nep_total")]]
    valido <- !is.na(nep) & nep >= 2 & !is.na(tot) & tot > 0 & nep / tot >= 0.6
    fr[[paste0("post_", f, "Hz_di")]][!valido] <- NA; fallas <- fallas + !valido
  }
  cat("Criterios de retención del protocolo: sujetos con índice que fallan en 2 o más frecuencias:",
      sum(fallas[con_di] >= 2), "de", sum(con_di), "\n")
  anotar("retencion_fallan", sum(fallas[con_di] >= 2)); anotar("retencion_total", sum(con_di))
  S[[length(S) + 1]] <- sens_uno(largo(fr[fallas < 2, ]), "(xiii) retención del protocolo: 4 s y 60 % de épocas por frecuencia, fuera si falla en 2 o más")
}
for (v in c("epoca_1s", "epoca_4s", "ref_promedio", "umbral_200", "ojos_ambos", "rechazo_protocolo")) {
  x <- leer(paste0("features_fotica_", v, ".csv")); if (is.null(x)) next
  S[[length(S) + 1]] <- sens_uno(largo(prep(x) %>% filter(sub_id %in% fot$sub_id)), paste0("(xiv) protocolo, variante ", v))
}
# (xv) Análisis del protocolo sobre los derivados que distribuyen los autores (filtro de 0,5 a 45 Hz, referencia A1-A2,
# ASR e ICA con ICLabel), con los eventos del crudo llevados al eje de tiempo de cada derivado (01_procesar_eeg.py).
x <- leer("features_derivados_autores.csv")
if (!is.null(x)) {
  x <- prep(x)
  cat("Derivados de los autores: tiempo quitado por el ASR, mediana", round(median(x$quitado_asr_s / x$dur_crudo_s) * 100, 1),
      "% del registro; desfase máximo de los marcadores", max(x$desfase_max_s, na.rm = TRUE), "s\n")
  anotar("deriv_quitado_pct_med", median(x$quitado_asr_s / x$dur_crudo_s) * 100)
  anotar("deriv_quitado_pct_p25", quantile(x$quitado_asr_s / x$dur_crudo_s, .25) * 100)
  anotar("deriv_quitado_pct_p75", quantile(x$quitado_asr_s / x$dur_crudo_s, .75) * 100)
  anotar("deriv_desfase_max", max(x$desfase_max_s, na.rm = TRUE))
  S[[length(S) + 1]] <- sens_uno(largo(x %>% filter(sub_id %in% fot$sub_id)), "(xv) derivados de los autores, mismos sujetos que el principal")
  S[[length(S) + 1]] <- sens_uno(largo(x), "(xv) derivados de los autores, todos los sujetos con datos")
}
S <- bind_rows(S); print(S, row.names = FALSE); guardar(S, "sensibilidades_10Hz.csv")

# 6b. H1 del protocolo ---------------------------------------------------------------------------------------
titulo("6b. H1 del protocolo: amplitud en la frecuencia de estímulo en O1, O2, Pz, P3 y P4 (µV/raíz de Hz)")
h1_largo <- function(d, nsec = 2) bind_rows(lapply(FRECS, function(f) {
  a <- paste0("h1_", f, "Hz_amp"); if (!a %in% names(d)) return(NULL)
  data.frame(sub_id = d$sub_id, group_label = d$group_label, age = d$age, sex_M = d$sex_M, freq_f = factor(f, levels = FRECS),
             amp = d[[a]], dur_s = nsec * d[[paste0("h1_", f, "Hz_nep")]]) })) %>% filter(!is.na(amp))
h1_pruebas <- function(lh, etiqueta, y = "log(amp)") {
  m <- lmer(as.formula(paste(y, "~ group_label * freq_f + age + sex_M + dur_s + (1 | sub_id)")), data = lh, REML = TRUE)
  jt <- as.data.frame(joint_tests(m, by = "freq_f")); jt <- jt[jt$`model term` == "group_label", ]
  list(m = m, efecto = data.frame(variante = etiqueta, y = y, freq = as.character(jt$freq_f), F = jt$F.ratio, df1 = jt$df1, df2 = jt$df2,
                                  p = jt$p.value, p_BH = p.adjust(jt$p.value, "BH"), n_sujetos = length(unique(lh$sub_id))))
}
if (all(paste0("h1_", FRECS, "Hz_amp") %in% names(fot))) {
  lh <- h1_largo(fot)
  dh <- lh %>% group_by(freq_f, group_label) %>% summarise(n = n(), media = mean(amp), de = sd(amp), mediana = median(amp),
    p25 = quantile(amp, .25), p75 = quantile(amp, .75), media_geom = exp(mean(log(amp))), dur_mediana_s = median(dur_s))
  print(as.data.frame(dh)); guardar(dh, "H1_amplitud_descriptivos.csv")
  H1 <- list(); H1c <- list(); H1d <- list()
  for (y in c("amp", "log(amp)")) {
    r <- h1_pruebas(lh, "principal", y)
    H1[[y]] <- r$efecto; H1c[[y]] <- contrastes(r$m, paste0("H1, LMM ", y))
    H1d[[y]] <- diag_resid(residuals(r$m), lh$group_label, paste("H1, LMM", y))
  }
  H1d <- bind_rows(H1d); print(H1d); guardar(H1d, "H1_supuestos.csv")
  for (v in c("minimo", "ica_sin_regla", "epoca_1s", "epoca_4s", "ref_promedio", "umbral_200", "ojos_ambos", "rechazo_protocolo")) {
    x <- leer(paste0("features_fotica_", v, ".csv")); if (is.null(x)) next
    x <- prep(x) %>% filter(sub_id %in% fot$sub_id)
    nsec <- if (v == "epoca_1s") 1 else if (v == "epoca_4s") 4 else 2
    H1[[v]] <- h1_pruebas(h1_largo(x, nsec), v)$efecto
  }
  H1 <- bind_rows(H1); print(H1, row.names = FALSE); guardar(H1, "H1_efecto_de_grupo_por_frecuencia.csv")
  H1c <- bind_rows(H1c); print(H1c, row.names = FALSE); guardar(H1c, "H1_contrastes.csv")
  for (i in which(H1$variante == "principal")) anotar(paste0("H1_", H1$y[i], "_", H1$freq[i], "Hz_pBH"), H1$p_BH[i])
}

# 7. Control del alfa sin estímulo (B1) ----------------------------------------------------------------------
titulo("7. Control B1: el mismo índice con ojos cerrados y sin estímulo")
if ("post_nostim_di_10Hz" %in% names(fot)) {
  ns <- fot %>% select(group_label, secs_nostim, post_nostim_nep, all_of(paste0("post_nostim_di_", FRECS, "Hz"))) %>%
    pivot_longer(starts_with("post_nostim_di"), names_to = "freq", values_to = "di") %>% filter(!is.na(di)) %>%
    group_by(freq, group_label) %>% summarise(n = n(), segundos_mediana = median(secs_nostim), epocas_mediana = median(post_nostim_nep),
    media = mean(di), de = sd(di), mediana = median(di), p25 = quantile(di, .25), p75 = quantile(di, .75), media_geom = exp(mean(log(di))))
  cat("Índice sin estímulo (tramos entre bloques), por frecuencia y grupo\n"); print(as.data.frame(ns)); guardar(ns, "B1_indice_sin_estimulo.csv")
  controles <- list(sin_estimulo = fot %>% transmute(sub_id, control = post_nostim_di_10Hz))
  if (!is.null(rep) && "rest_post_di_10Hz" %in% names(rep)) controles$reposo_ds004504 <- rep %>% transmute(sub_id, control = rest_post_di_10Hz)
  B1 <- list()
  for (nc in names(controles)) {
    dd <- fot %>% select(sub_id, group_label, age, sex_M, post_10Hz_nep, fotica = post_10Hz_di) %>%
      inner_join(controles[[nc]], by = "sub_id") %>% filter(!is.na(fotica), !is.na(control), control > 0)
    cat("\n--- Control:", nc, "| sujetos con ambos:", nrow(dd), "\n")
    lg <- dd %>% pivot_longer(c(fotica, control), names_to = "condicion", values_to = "di") %>%
      mutate(condicion = factor(condicion, levels = c("control", "fotica")))
    for (y in c("log(di)", "di")) {
      m <- lmer(as.formula(paste(y, "~ group_label * condicion + age + sex_M + (1 | sub_id)")), data = lg, REML = TRUE)
      print(anova(m, type = 3))
      em <- emmeans(m, ~ group_label | condicion)
      dentro <- as.data.frame(summary(contrast(em, "trt.vs.ctrl", ref = 1, adjust = "none"), infer = c(TRUE, TRUE), type = "response"))
      inter <- as.data.frame(summary(contrast(emmeans(m, ~ group_label * condicion), interaction = c(group_label = "trt.vs.ctrl", condicion = "revpairwise")),
                                     infer = c(TRUE, TRUE), type = "response"))
      cat("Contrastes de grupo dentro de cada condición, escala", y, "\n"); print(dentro)
      cat("Interacción grupo x condición (cuánto cambia el contraste de grupo con el estímulo)\n"); print(inter)
      B1[[paste(nc, y)]] <- bind_rows(dentro %>% mutate(tipo = "dentro de condición"), inter %>% mutate(tipo = "interacción")) %>% mutate(control = nc, escala = y)
    }
    a <- lm(log(fotica) ~ group_label + log(control) + age + sex_M + post_10Hz_nep, data = dd)
    ca <- coeftest(a, vcov = vcovHC(a, "HC3")); ci_a <- coefci(a, vcov. = vcovHC(a, "HC3"))
    cat("ANCOVA: log(índice fótico) ajustado por log(índice de control), EE HC3\n"); print(ca[2:4, ])
    for (g in c("AD", "FTD")) {
      t <- paste0("group_label", g)
      anotar(paste0("B1_", nc, "_ancova_", g), exp(ca[t, 1])); anotar(paste0("B1_", nc, "_ancova_", g, "_li"), exp(ci_a[t, 1]))
      anotar(paste0("B1_", nc, "_ancova_", g, "_ls"), exp(ci_a[t, 2])); anotar(paste0("B1_", nc, "_ancova_", g, "_p"), ca[t, 4])
    }
    anotar(paste0("B1_", nc, "_ancova_n"), nobs(a))
    rho <- cor.test(dd$fotica, dd$control, method = "spearman", exact = FALSE)
    cat("Correlación de Spearman entre el índice fótico y el de control a 10 Hz:", rho$estimate, "p =", rho$p.value, "\n")
    anotar(paste0("B1_", nc, "_rho"), rho$estimate); anotar(paste0("B1_", nc, "_rho_p"), rho$p.value); anotar(paste0("B1_", nc, "_n"), nrow(dd))
  }
  guardar(bind_rows(B1), "B1_modelos.csv")
}

# 8. Cociente theta/alfa y frecuencia alfa individual -------------------------------------------------------
titulo("8. TAR durante 10 Hz y en reposo; IAF en reposo")
ols <- function(f, d, nombre) {
  m <- lm(f, data = d); ct <- coeftest(m, vcov = vcovHC(m, "HC3")); ci <- coefci(m, vcov. = vcovHC(m, "HC3"))
  data.frame(modelo = nombre, termino = rownames(ct), estimacion = ct[, 1], ee_HC3 = ct[, 2], li = ci[, 1], ls = ci[, 2], p = ct[, 4], n = nobs(m))[2:3, ]
}
T8 <- list(ols(post_10Hz_tar ~ group_label + age + sex_M, fot, "TAR fótica 10 Hz, OLS"),
           ols(log(post_10Hz_tar) ~ group_label + age + sex_M, fot, "log TAR fótica 10 Hz, OLS"),
           ols(post_10Hz_tar ~ group_label + age + sex_M + post_10Hz_nep, fot, "TAR fótica 10 Hz, OLS con épocas"))
print(fot %>% group_by(group_label) %>% summarise(tar10_media = mean(post_10Hz_tar, na.rm = TRUE), tar10_de = sd(post_10Hz_tar, na.rm = TRUE),
  tar10_mediana = median(post_10Hz_tar, na.rm = TRUE), iaf10_media = mean(post_10Hz_IAF, na.rm = TRUE), iaf10_de = sd(post_10Hz_IAF, na.rm = TRUE)) %>% as.data.frame())
if (!is.null(rep)) {
  T8 <- c(T8, list(ols(rest_post_tar ~ group_label + age + sex_M, rep, "TAR reposo, OLS"),
                   ols(log(rest_post_tar) ~ group_label + age + sex_M, rep, "log TAR reposo, OLS"),
                   ols(rest_post_IAF ~ group_label + age + sex_M, rep, "IAF reposo, OLS")))
  print(rep %>% group_by(group_label) %>% summarise(n = n(), tar_media = mean(rest_post_tar), tar_de = sd(rest_post_tar), tar_mediana = median(rest_post_tar),
    iaf_media = mean(rest_post_IAF, na.rm = TRUE), iaf_de = sd(rest_post_IAF, na.rm = TRUE)) %>% as.data.frame())
  cat("Levene (mediana) para la IAF de reposo: p =", car::leveneTest(rest_post_IAF ~ group_label, rep)$`Pr(>F)`[1], "\n")
}
T8 <- bind_rows(T8); print(T8, row.names = FALSE); guardar(T8, "tar_iaf.csv")

# 9. Sexo (exploratorio) -------------------------------------------------------------------------------------
titulo("9. Sexo (exploratorio): contraste a 10 Hz en cada sexo e interacción grupo x sexo")
SX <- list()
for (y in c("di", "log(di)")) {
  for (s in c(1, 0)) {
    ds <- long %>% filter(sex_M == s)
    m <- lmer(as.formula(paste(y, "~ group_label * freq_f + age + nep + (1 | sub_id)")), data = ds, REML = TRUE)
    SX[[paste(y, s)]] <- a10(contrastes(m, paste0(ifelse(s == 1, "hombres", "mujeres"), " [", y, "], n = ", length(unique(ds$sub_id)))))
  }
  ms <- lmer(as.formula(paste(y, "~ group_label * freq_f * factor(sex_M) + age + nep + (1 | sub_id)")), data = long, REML = TRUE)
  cc <- as.data.frame(summary(contrast(emmeans(ms, ~ group_label | freq_f * sex_M), interaction = c(group_label = "trt.vs.ctrl", sex_M = "pairwise"),
                                       by = "freq_f"), infer = c(TRUE, TRUE), type = "response")) %>% filter(freq_f == "10")
  cat("Interacción grupo x sexo a 10 Hz, escala", y, "\n"); print(cc)
  SX[[paste(y, "int")]] <- data.frame(modelo = paste0("interacción grupo x sexo [", y, "]"), contraste = cc[[1]], freq = "10",
    estimacion = cc[[intersect(c("estimate", "ratio"), names(cc))[1]]], li = cc[[intersect(c("lower.CL", "asymp.LCL"), names(cc))[1]]],
    ls = cc[[intersect(c("upper.CL", "asymp.UCL"), names(cc))[1]]], p = cc$p.value, p_BH = NA)
}
SX <- bind_rows(SX); print(SX, row.names = FALSE); guardar(SX, "sexo_10Hz.csv")
print(table(fot$group_label, fot$sex))

# 10. EA frente a DFT ----------------------------------------------------------------------------------------
titulo("10. EA frente a DFT a 10 Hz")
em10 <- emmeans(m_raw, ~ group_label | freq_f, at = list(freq_f = "10"))
cat("Diferencia EA - DFT del modelo especificado con IC del 95 % y del 90 %:\n")
print(summary(pairs(em10), infer = c(TRUE, TRUE), level = 0.95)); print(summary(pairs(em10), infer = c(TRUE, TRUE), level = 0.90))
g <- effectsize::hedges_g(post_10Hz_di ~ group_label, data = d10 %>% filter(group_label %in% c("AD", "FTD")) %>% droplevels())
print(g)
# Criterio de tamaño de la H2 del protocolo (g de Hedges >= 0,5 a 10 Hz). Con vectores, g = (media de a - media de b) / DE combinada.
g_h2 <- function(a, b, log = FALSE) {
  x <- d10$post_10Hz_di[d10$group_label == a]; y <- d10$post_10Hz_di[d10$group_label == b]
  if (log) { x <- log(x); y <- log(y) }
  r <- effectsize::hedges_g(x, y, ci = 0.95)
  data.frame(contraste = paste(a, "-", b), escala = if (log) "log" else "original", n_a = length(x), n_b = length(y),
             g = r$Hedges_g, li = r$CI_low, ls = r$CI_high)
}
GH <- bind_rows(lapply(c(FALSE, TRUE), function(l) bind_rows(g_h2("AD", "CN", l), g_h2("FTD", "CN", l), g_h2("AD", "FTD", l))))
cat("\ng de Hedges a 10 Hz (H2 del protocolo: EA - CN <= -0,5)\n"); print(GH, row.names = FALSE); guardar(GH, "H2_hedges_g.csv")
for (i in seq_len(nrow(GH))) anotar(paste0("g_", gsub(" - ", "_", GH$contraste[i]), "_", GH$escala[i]), GH$g[i])
pac <- d10 %>% filter(group_label %in% c("AD", "FTD")) %>% droplevels()
cat("\nSolo pacientes, OLS a 10 Hz con y sin MMSE (A1b, exploratorio), EE HC3\n")
PM <- list()
for (f in c("post_10Hz_di ~ group_label + age + sex_M + post_10Hz_nep", "post_10Hz_di ~ group_label + mmse + age + sex_M + post_10Hz_nep",
            "log(post_10Hz_di) ~ group_label + age + sex_M + post_10Hz_nep", "log(post_10Hz_di) ~ group_label + mmse + age + sex_M + post_10Hz_nep")) {
  m <- lm(as.formula(f), pac); ct <- coeftest(m, vcov = vcovHC(m, "HC3")); ic <- coefci(m, vcov. = vcovHC(m, "HC3"))
  PM[[length(PM) + 1]] <- data.frame(modelo = f, escala = if (grepl("^log", f)) "log" else "original", con_mmse = grepl("mmse", f),
    estimacion_FTD_menos_AD = ct["group_labelFTD", 1], li = ic["group_labelFTD", 1], ls = ic["group_labelFTD", 2],
    p = ct["group_labelFTD", 4], n = nobs(m))
  cat(f, "| FTD - AD:", round(ct["group_labelFTD", 1], 3), "EE", round(ct["group_labelFTD", 2], 3), "p", signif(ct["group_labelFTD", 4], 3),
      if (grepl("mmse", f)) paste("| MMSE:", round(ct["mmse", 1], 3), "p", signif(ct["mmse", 4], 3)) else "", "\n")
}

PM <- bind_rows(PM); guardar(PM, "pacientes_mmse_10Hz.csv")

# 11. Gravedad dentro de la EA -------------------------------------------------------------------------------
titulo("11. Gravedad dentro de la EA")
dad <- d10 %>% filter(group_label == "AD")
st <- cor.test(dad$post_10Hz_di, dad$mmse, method = "spearman", exact = FALSE)
cat("Spearman rho =", st$estimate, "p =", st$p.value, "n =", nrow(dad), "\n")
print(coef(summary(lm(post_10Hz_di ~ mmse + age, dad))))
r1 <- rank(dad$post_10Hz_di); r2 <- rank(dad$mmse); ra <- rank(dad$age)
rp <- cor(resid(lm(r1 ~ ra)), resid(lm(r2 ~ ra))); tp <- rp * sqrt((nrow(dad) - 3) / (1 - rp^2))
cat("Spearman parcial controlando la edad:", rp, "p =", 2 * pt(-abs(tp), nrow(dad) - 3), "\n")
anotar("ad_mmse_rho_parcial", rp); anotar("ad_mmse_p_parcial", 2 * pt(-abs(tp), nrow(dad) - 3))
anotar("ad_mmse_rho", unname(st$estimate)); anotar("ad_mmse_p", st$p.value); anotar("ad_mmse_n", nrow(dad))

# 12. Cifras clave -------------------------------------------------------------------------------------------
for (i in seq_len(nrow(c_raw))) { x <- c_raw[i, ]; k <- paste0("lmm_", gsub(" ", "", x$contraste), "_", x$freq)
  anotar(paste0(k, "_est"), x$estimacion); anotar(paste0(k, "_li"), x$li); anotar(paste0(k, "_ls"), x$ls); anotar(paste0(k, "_p"), x$p); anotar(paste0(k, "_pBH"), x$p_BH) }
for (i in seq_len(nrow(c_log))) { x <- c_log[i, ]; k <- paste0("log_", gsub(" ", "", x$contraste), "_", x$freq)
  anotar(paste0(k, "_razon"), x$estimacion); anotar(paste0(k, "_li"), x$li); anotar(paste0(k, "_ls"), x$ls); anotar(paste0(k, "_p"), x$p); anotar(paste0(k, "_pBH"), x$p_BH) }
cif <- data.frame(clave = names(CIFRAS), valor = unlist(CIFRAS)); guardar(cif, "cifras_clave.csv")
cat("\nListo:", nrow(cif), "cifras clave en", file.path(SAL, "cifras_clave.csv"), "\n")
sessionInfo()
