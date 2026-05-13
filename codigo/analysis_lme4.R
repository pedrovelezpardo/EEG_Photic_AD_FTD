# =====================================================================
# Proyecto EEG — Análisis estadístico formal con modelos mixtos en R
# =====================================================================
# Autor: Pedro Velez Pardo + co-investigadores (Universidad CES)
# Input: features_ica.csv (generado por el notebook Colab)
# Output: tablas de resultados publicables, figuras
# 
# Modelos mixtos con lme4 son el "gold standard" en biostatística clínica;
# revistas como Brain, NeuroImage Clinical y Clinical Neurophysiology
# esperan este tipo de análisis para datos longitudinales o repeated-measures.
#
# Aquí tratamos cada sujeto como agrupación (random intercept) cuando
# analizamos repeated-measures sobre las 4 frecuencias de estímulo.
# =====================================================================

# --- Instalación (correr una vez) ---
# install.packages(c("lme4", "lmerTest", "emmeans", "effectsize",
#                    "ggplot2", "dplyr", "tidyr", "broom.mixed", "performance"))

library(lme4)         # Modelos mixtos
library(lmerTest)     # p-values con denominator df (Satterthwaite)
library(emmeans)      # Medias marginales ajustadas y contrastes
library(effectsize)   # Tamaños de efecto
library(ggplot2)
library(dplyr)
library(tidyr)
library(broom.mixed)  # Tidy outputs from lme4
library(performance)  # Check model assumptions

# --- Cargar datos ---
# Cambia la ruta a donde tengas tu features_ica.csv
INPUT  <- "~/Google Drive/My Drive/EEG_Photic_AD_FTD/datos/features_ica.csv"
OUTPUT <- "~/Google Drive/My Drive/EEG_Photic_AD_FTD/modelos/"

df <- read.csv(INPUT)
df$group_label <- factor(ifelse(df$group=="A", "AD",
                          ifelse(df$group=="C", "CN", "FTD")),
                          levels = c("CN","AD","FTD"))
df$sex_M <- as.numeric(df$sex == "M")
df$sub_id <- factor(df$sub_id)

# Suma de épocas limpias como proxy de calidad
ep_cols <- grep("_nep$", names(df), value = TRUE)
df$n_epochs_total <- rowSums(df[, ep_cols], na.rm = TRUE)

cat("\n========== DATOS ==========\n")
cat("n total:", nrow(df), "\n")
print(table(df$group_label))
cat("\nMedias por grupo:\n")
print(df %>% group_by(group_label) %>%
        summarise(age=mean(age), mmse=mean(mmse), n=n()))

# =====================================================================
# MODELO 1 — Driving Index a 10 Hz (ROI posterior)
# OLS porque es UNA medida por sujeto a 10 Hz; mixto sólo si juntamos freqs.
# =====================================================================
cat("\n========== MODELO 1: DRIVING INDEX A 10 Hz ==========\n")
m1 <- lm(post_10Hz_di ~ group_label + age + sex_M + n_epochs_total, data = df)
print(summary(m1))
cat("\nIntervalos de confianza 95%:\n")
print(confint(m1))

# Effect size η² (eta cuadrado parcial)
cat("\nTamaño de efecto:\n")
print(effectsize::eta_squared(m1, partial = TRUE, ci = 0.95))

# Pairwise contrasts con corrección Tukey
cat("\nPost-hoc (Tukey HSD):\n")
em1 <- emmeans(m1, ~ group_label)
print(pairs(em1, adjust = "tukey"))
print(eff_size(em1, sigma = sigma(m1), edf = df.residual(m1)))

# Verificar supuestos
cat("\nDiagnóstico del modelo:\n")
print(check_model(m1) -> diag1)

# =====================================================================
# MODELO 2 — Modelo mixto: Driving Index ~ grupo × frecuencia
# Long format: cada sujeto contribuye 4 observaciones (5, 10, 15, 20 Hz)
# Random intercept por sujeto.
# =====================================================================
cat("\n========== MODELO 2: MIXTO sobre todas las frecuencias ==========\n")
# Construir long format
di_cols <- paste0("post_", c(5,10,15,20), "Hz_di")
df_long <- df %>%
  select(sub_id, group_label, age, sex_M, n_epochs_total, all_of(di_cols)) %>%
  pivot_longer(cols = all_of(di_cols), names_to = "freq_str", values_to = "di") %>%
  mutate(freq = as.numeric(gsub(".*_(\\d+)Hz_.*", "\\1", freq_str)),
         freq_f = factor(freq, levels = c(5,10,15,20))) %>%
  filter(!is.na(di))

cat("\nLong format:", nrow(df_long), "observaciones\n")

m2 <- lmer(di ~ group_label * freq_f + age + sex_M + n_epochs_total + (1 | sub_id),
           data = df_long, REML = TRUE)
print(summary(m2))

# Tabla ANOVA con Satterthwaite df
cat("\nANOVA tipo III (Satterthwaite):\n")
print(anova(m2, type = 3))

# Effect sizes
cat("\nTamaños de efecto:\n")
print(effectsize::eta_squared(m2, partial = TRUE, ci = 0.95))

# Pairwise por frecuencia
cat("\nPost-hoc: grupo dentro de cada frecuencia (Tukey):\n")
em2 <- emmeans(m2, ~ group_label | freq_f)
print(pairs(em2, adjust = "tukey"))

# =====================================================================
# MODELO 3 — Theta / Alpha Ratio (slowing posterior)
# =====================================================================
cat("\n========== MODELO 3: THETA/ALPHA RATIO ==========\n")
m3 <- lm(post_10Hz_tar ~ group_label + age + sex_M, data = df)
print(summary(m3))
print(emmeans(m3, ~ group_label) %>% pairs(adjust = "tukey"))
print(effectsize::eta_squared(m3, partial = TRUE, ci = 0.95))

# =====================================================================
# MODELO 4 — Asociación con MMSE DENTRO de AD
# =====================================================================
cat("\n========== MODELO 4: MMSE × DI DENTRO de AD ==========\n")
df_AD <- df %>% filter(group_label == "AD") %>%
  filter(!is.na(post_10Hz_di), !is.na(mmse), !is.na(age))
cat("n AD =", nrow(df_AD), "\n")
m4 <- lm(post_10Hz_di ~ mmse + age, data = df_AD)
print(summary(m4))
# Correlación parcial
m4_partial <- lm(post_10Hz_di ~ mmse + age, data = df_AD)
cat("Spearman ρ (sin ajuste):", cor(df_AD$post_10Hz_di, df_AD$mmse, method = "spearman"), "\n")

# =====================================================================
# MODELO 5 — Conectividad wPLI posterior
# (solo si tienes el archivo wpli_10Hz.csv)
# =====================================================================
wpli_path <- gsub("features_ica", "wpli_10Hz", INPUT)
if (file.exists(wpli_path)) {
  cat("\n========== MODELO 5: wPLI posterior intra-ROI ==========\n")
  dfw <- read.csv(wpli_path)
  dfw$group_label <- factor(ifelse(dfw$group=="A","AD",
                              ifelse(dfw$group=="C","CN","FTD")),
                              levels = c("CN","AD","FTD"))
  # Merge con demográficos
  dfw <- merge(dfw, df[, c("sub_id","age","sex_M")], by = "sub_id")
  m5 <- lm(wpli_10Hz_post_post ~ group_label + age + sex_M, data = dfw)
  print(summary(m5))
  print(emmeans(m5, ~ group_label) %>% pairs(adjust="tukey"))
}

# =====================================================================
# Exportar resultados a tabla de publicación
# =====================================================================
cat("\n========== EXPORTANDO RESULTADOS ==========\n")
results_summary <- broom.mixed::tidy(m1, conf.int = TRUE) %>%
  filter(grepl("group_label", term))
results_summary$model <- "DI 10 Hz (OLS ajustado)"
write.csv(results_summary, file.path(OUTPUT, "lm_di_10Hz_results.csv"), row.names = FALSE)

mixed_results <- broom.mixed::tidy(m2, effects = "fixed", conf.int = TRUE) %>%
  filter(grepl("group_label", term))
write.csv(mixed_results, file.path(OUTPUT, "lmer_di_all_freqs_results.csv"), row.names = FALSE)

# =====================================================================
# Figura: medias marginales con CI95% por grupo y frecuencia
# =====================================================================
em2_df <- as.data.frame(emmeans(m2, ~ group_label | freq_f))
em2_df$freq_n <- as.numeric(as.character(em2_df$freq_f))

p <- ggplot(em2_df, aes(x = freq_n, y = emmean, color = group_label,
                         fill = group_label, group = group_label)) +
  geom_line(linewidth = 1.2, position = position_dodge(0.3)) +
  geom_point(size = 4, position = position_dodge(0.3)) +
  geom_errorbar(aes(ymin = lower.CL, ymax = upper.CL), width = 0.5,
                 position = position_dodge(0.3), linewidth = 0.7) +
  scale_color_manual(values = c("CN"="#2ca02c","AD"="#d62728","FTD"="#1f77b4")) +
  scale_fill_manual(values = c("CN"="#2ca02c","AD"="#d62728","FTD"="#1f77b4")) +
  labs(x = "Frecuencia de estímulo (Hz)",
       y = "Driving Index ajustado [IC95%]",
       title = "Respuesta photic driving por grupo y frecuencia",
       subtitle = "Modelo mixto con random intercept por sujeto, ajustado por edad y sexo",
       color = "Grupo", fill = "Grupo") +
  theme_bw(base_size = 12) +
  theme(legend.position = "top",
        plot.title = element_text(face = "bold"))
print(p)
ggsave(file.path(OUTPUT, "fig_lmer_di_por_freq.png"), p, width = 9, height = 5.5, dpi = 150)

cat("\nFIN. Resultados en:", OUTPUT, "\n")
