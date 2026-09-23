library(clusterProfiler)
library(org.Hs.eg.db)
library(enrichplot)
Europe1_gene <- read.table("C:/COVID19_Transcriptomics_DB/Tables/Europe1/Differential_Expression_Analysis/significant_genes_severe_vs_healthy_padj0.05.txt",
                           header = TRUE,
                           sep = "\t")
View(Europe1_gene)
genes <- Europe1_gene$Geneid
library(clusterProfiler)
library(org.Hs.eg.db)

gene_df <- bitr(
  genes,
  fromType = "ENSEMBL",
  toType = "ENTREZID",
  OrgDb = org.Hs.eg.db
)

gene_list <- gene_df$ENTREZID
ego <- enrichGO(
  gene          = gene_list,
  OrgDb         = org.Hs.eg.db,
  keyType       = "ENTREZID",
  ont           = "BP",
  pAdjustMethod = "BH",
  pvalueCutoff  = 0.05,
  qvalueCutoff  = 0.05,
  readable      = TRUE
)
head(ego)
library(clusterProfiler)

ego_simplified <- simplify(ego, cutoff=0.7, by="p.adjust", select_fun=min)
write.csv(as.data.frame(ego_simplified), "C:/COVID19_Transcriptomics_DB/Tables/Europe1/GO_results_cleanseverevshealthy.csv")

#Gene map
library(tidyr)
library(dplyr)

go_df <- as.data.frame(ego_simplified)

go_gene_map <- go_df %>%
  separate_rows(geneID, sep = "/") %>%
  rename(GO_ID = ID, Gene = geneID)

write.csv(go_gene_map, "C:/COVID19_Transcriptomics_DB/Tables/Europe1/GO_gene_mapsevere_vs_healthy.csv", row.names = FALSE)

library(enrichplot)
library(ggplot2)
library(stringr)

# Remove any line breaks (keep labels in ONE line)

ego_simplified@result$Description <- str_wrap(
  ego_simplified@result$Description,
  width = 120  # 🔥 increase width → fewer line breaks
)

p_bar <- barplot(
  ego_simplified,
  showCategory = 15
) +
  theme_bw() +
  coord_cartesian(clip = "off") +
  theme(
    axis.text.y = element_text(size = 17.1, face = "bold"),  # smaller text
    axis.text.x = element_text(size = 15),
    axis.title = element_text(size = 18, face = "bold"),
    
    # Increase left margin for long labels
    plot.margin = margin(5.5, 5.5, 5.5, 120)
  )

# 🔥 Increase WIDTH (most important for single-line labels)
tiff("C:/COVID19_Transcriptomics_DB/Plots/Europe1/GO_barplot_severe_vs_healthy.tiff",
     width = 15,   # <-- key change
     height = 18,
     units = "in",
     res = 600)

print(p_bar)
dev.off()

#Dotplot
library(clusterProfiler)
library(enrichplot)
library(ggplot2)
library(stringr)

# -----------------------------
# 1. Clean & format labels (max 2 lines)
library(stringr)

# Find the exact label (copy EXACT text from your data)
# Find the exact label (copy EXACT text from your data)
ego_simplified@result$Description <- ifelse(
  ego_simplified@result$Description == "adaptive immune response based on somatic recombination of immune receptors built from immunoglobulin superfamily domains",
  
  # Wrap ONLY this one
  str_wrap(
    ego_simplified@result$Description,
    width = 80   # adjust to make it 2 lines
  ),
  
  # Keep others unchanged
  ego_simplified@result$Description
)
# -----------------------------
# 2. Create dotplot
# -----------------------------
p_dot <- dotplot(
  ego_simplified,
  showCategory = 12   # reduce clutter (10–15 acceptable)
) +
  theme_bw() +
  coord_cartesian(clip = "off") +
  scale_size(range = c(6, 12)) +
  theme(
    axis.text.y = element_text(size = 16, face = "bold", lineheight = 1.1),
    axis.text.x = element_text(size = 14),
    axis.title = element_text(size = 17, face = "bold"),
    legend.text = element_text(size = 15),
    
    # balanced spacing (no excessive left gap)
    plot.margin = margin(3, 21, 5.5, 30)
  )

# -----------------------------
# 3. Save as high-quality TIFF
# -----------------------------
tiff("C:/COVID19_Transcriptomics_DB/Plots/USA/GO_dotplot_severe_vs_healthy.tiff",
     width = 16,
     height = 16,
     units = "in",
     res = 600)

print(p_dot)
dev.off()

#Emplot
# ===============================
# 1. Load libraries
# ===============================
library(clusterProfiler)
library(enrichplot)
library(ggplot2)
library(stringr)

# ===============================
# 2. Clean GO descriptions
# ===============================
ego_simplified@result$Description <- str_replace_all(
  ego_simplified@result$Description, "\n", " "
)

# 🔥 shorten long labels (VERY IMPORTANT)
ego_simplified@result$Description <- str_trunc(
  ego_simplified@result$Description,
  width = 50
)

# ===============================
# 3. Compute similarity (MANDATORY)
# ===============================
ego_simplified <- pairwise_termsim(ego_simplified)

# ===============================
# 4. Create CLEAN enrichment map
# ===============================
p_map <- emapplot(
  ego_simplified,
  showCategory = 20,        # 🔥 reduce clutter
  layout = "kk",
  color = "p.adjust",
  cex_category = 1.8,
  cex_line = 0.6,
  min_edge = 0.3            # 🔥 remove weak connections
) +
  theme_bw() +
  theme(
    plot.title = element_text(size = 18, face = "bold"),
    legend.title = element_text(size = 14, face = "bold"),
    legend.text = element_text(size = 12),
    plot.margin = margin(10, 10, 10, 10)
  ) 

# ===============================
# 5. Save as 600 DPI TIFF
# ===============================
tiff("C:/COVID19_Transcriptomics_DB/Plots/Europe1/GO_enrichment_map_severe_vs_healthy.tiff",
     width = 15,
     height = 12,
     units = "in",
     res = 600,
     compression = "lzw")   # journal-friendly

print(p_map)

dev.off()

#ctne plot
# ===============================
# 1. Load libraries
# ===============================
library(clusterProfiler)
library(enrichplot)
library(ggplot2)
library(stringr)

# ===============================
# 2. Clean GO descriptions
# ===============================
ego_simplified@result$Description <- str_replace_all(
  ego_simplified@result$Description, "\n", " "
)

# 🔥 shorten long GO terms
ego_simplified@result$Description <- str_trunc(
  ego_simplified@result$Description,
  width = 50
)

# ===============================
# 3. Prepare geneList (logFC)
# ===============================
# IMPORTANT: names must match gene IDs used in enrichment

geneList <- USA_gene$log2FoldChange
names(geneList) <- rownames(USA_gene)

# remove NA values (VERY IMPORTANT)
geneList <- na.omit(geneList)

# ===============================
# 4. Create CNETPLOT
# ===============================
p_cnet <- cnetplot(
  ego_simplified,
  showCategory = 10,          # 🔥 keep small for clarity
  foldChange = geneList,      # 🔥 color genes by logFC
  circular = FALSE,
  colorEdge = TRUE,
  node_label = "all"
) +
  scale_color_gradient2(      # 🔥 better color scale
    low = "blue",
    mid = "white",
    high = "red",
    midpoint = 0,
    name = "log2FC"
  ) +
  theme_bw() +
  theme(
    legend.title = element_text(size = 16, face = "bold"),
    legend.text = element_text(size = 14)
  ) 

# ===============================
# 5. Save as 600 DPI TIFF
# ===============================
tiff("C:/COVID19_Transcriptomics_DB/Plots/Europe1/GO_cnetplot_severe_vs_healthy.tiff",
     width = 14,
     height = 14,
     units = "in",
     res = 600,
     compression = "lzw")

print(p_cnet)

dev.off()

# ===============================
# 1. Convert ENSEMBL → SYMBOL
# ===============================
library(clusterProfiler)
library(org.Hs.eg.db)
library(dplyr)

gene_map <- bitr(
  rownames(USA_gene),
  fromType = "ENSEMBL",
  toType = "SYMBOL",
  OrgDb = org.Hs.eg.db
)

# Add ENSEMBL column
USA_gene$ENSEMBL <- rownames(USA_gene)

# Merge mapping
USA_gene_mapped <- merge(
  USA_gene,
  gene_map,
  by = "ENSEMBL"
)

# Remove duplicates
USA_gene_mapped <- USA_gene_mapped[!duplicated(USA_gene_mapped$SYMBOL), ]

# Set SYMBOL as rownames
rownames(USA_gene_mapped) <- USA_gene_mapped$SYMBOL


# ===============================
# 2. Extract GO genes (ROBUST)
# ===============================
go_df <- as.data.frame(ego_simplified)

# Fix column types
go_df$geneID <- as.character(go_df$geneID)
go_df$p.adjust <- as.numeric(go_df$p.adjust)

# Sort manually
go_df <- go_df[order(go_df$p.adjust), ]

# Top GO terms
top15 <- go_df[1:15, ]

# Extract genes
top_genes <- unique(unlist(strsplit(top15$geneID, "/")))


# ===============================
# 3. Match genes
# ===============================
common_genes <- intersect(top_genes, rownames(USA_gene_mapped))

cat("Number of genes in heatmap:", length(common_genes), "\n")

if(length(common_genes) < 2){
  stop("Not enough genes — check ID mapping")
}


# ===============================
# 4. Extract expression (log2FC)
# ===============================
expr_matrix <- USA_gene_mapped[common_genes, "log2FoldChange", drop = FALSE]
expr_matrix <- na.omit(expr_matrix)
expr_matrix <- as.matrix(expr_matrix)

# Rename column
colnames(expr_matrix) <- "log2FC"


# ===============================
# 5. Heatmap (NO SCALING)
# ===============================
library(pheatmap)

pheatmap(
  expr_matrix,
  color = colorRampPalette(c("navy", "white", "firebrick3"))(100),
  fontsize_row = 6,
  fontsize_col = 12,
  cluster_rows = TRUE,
  cluster_cols = FALSE,
  show_rownames = TRUE,
  border_color = NA,
  main = "GO-associated Gene log2FoldChange"
)


# ===============================
# 6. Save (600 DPI TIFF)
# ===============================
tiff("C:/COVID19_Transcriptomics_DB/Plots/USA/GO_expression_heatmap_severe_vs_asymp.tiff",
     width = 8,
     height = 12,
     units = "in",
     res = 600,
     compression = "lzw")

pheatmap(
  expr_matrix,
  color = colorRampPalette(c("navy", "white", "firebrick3"))(100),
  fontsize_row = 6,
  fontsize_col = 12,
  cluster_rows = TRUE,
  cluster_cols = FALSE,
  show_rownames = TRUE,
  border_color = NA,
  main = "GO-associated Gene log2FoldChange"
)

dev.off()