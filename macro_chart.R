args <- commandArgs(trailingOnly = TRUE)
in_csv     <- args[1]
out_png    <- args[2]
out_shares <- args[3]

suppressPackageStartupMessages(library(ggplot2))

d <- read.csv(in_csv, stringsAsFactors = FALSE)

# wrap long recipe titles so they fit in the legend
d$label <- vapply(d$title,
                  function(t) paste(strwrap(t, 30), collapse = "\n"),
                  character(1))
d$label <- factor(d$label, levels = unique(d$label))

# calories from each macro: protein 4, carbs 4, fat 9 per gram
kcal_p <- d$protein_g * 4
kcal_c <- d$carbs_g   * 4
kcal_f <- d$fat_g     * 9
total  <- kcal_p + kcal_c + kcal_f
share  <- function(x) ifelse(total > 0, round(100 * x / total, 1), 0)

shares <- data.frame(id = d$id, title = d$title,
                     pct_protein = share(kcal_p),
                     pct_carbs   = share(kcal_c),
                     pct_fat     = share(kcal_f))
write.csv(shares, out_shares, row.names = FALSE)

# ---- donut chart: one ring per recipe, split by where the calories come from ----
macro_names <- c("Protein", "Carbs", "Fat")

donut <- data.frame(
  recipe = rep(d$label, 3),
  macro  = factor(rep(macro_names, each = nrow(d)), levels = macro_names),
  pct    = c(shares$pct_protein, shares$pct_carbs, shares$pct_fat)
)
donut$text <- ifelse(donut$pct >= 5, paste0(round(donut$pct), "%"), "")

# total calories shown in the hole of each ring
centre <- data.frame(recipe = d$label,
                     text = paste0(round(d$calories), "\nkcal"))

p <- ggplot(donut, aes(x = 2, y = pct, fill = macro)) +
  geom_col(width = 1, colour = "white") +
  geom_text(aes(label = text),
            position = position_stack(vjust = 0.5),
            colour = "white", fontface = "bold", size = 4) +
  geom_text(data = centre, aes(x = 0.5, y = 0, label = text),
            inherit.aes = FALSE, size = 4.5, lineheight = 0.9) +
  coord_polar(theta = "y") +
  xlim(0.5, 2.5) +
  facet_wrap(~recipe) +
  scale_fill_manual(values = c(Protein = "#3B7A57",
                               Carbs   = "#D99A1E",
                               Fat     = "#8E6BBF"),
                    name = NULL) +
  labs(title = NULL) +
  theme_void(base_size = 13) +
  theme(legend.position = "bottom",
        plot.title = element_text(face = "bold", hjust = 0.5),
        strip.text = element_text(face = "bold", margin = margin(b = 6)))

ggsave(out_png, p, width = 8, height = 4.8, dpi = 300, bg = "white")