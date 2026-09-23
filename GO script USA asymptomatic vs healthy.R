library(DESeq2)
library(sva)
library(ggplot2)
countsIndia <- read.table("C:/Users/meghn/Downloads/counts(correct one for analysis).txt", header=TRUE)
View(countsIndia)
India_metadata <- read.table("C:/Users/meghn/Documents/Final metadataInd.txt", header=TRUE)
View(India_metadata)

India_metadata$Condition <- factor(India_metadata$Condition)
India_metadata$Gender <- factor(India_metadata$Gender)

# --- tidy metadata ---
India_metadata$Condition <- factor(India_metadata$Condition)

India_metadata$Condition <- relevel(
  India_metadata$Condition,
  ref = "Healthy"
)
India_metadata$Condition <- factor(India_metadata$Condition)
India_metadata$Gender <- factor(India_metadata$Gender)
India_metadata$Batch <- as.factor(India_metadata$Batch)
India_metadata$Age <- as.numeric(scale(India_metadata$Age))   # numeric, no attributes

# Use the Sample column as rownames
rownames(India_metadata) <- India_metadata$Sample

# Remove the Sample column to avoid duplication
India_metadata$Sample <- NULL

# Clean any whitespace
rownames(India_metadata) <- trimws(rownames(India_metadata))
colnames(countsIndia)   <- trimws(colnames(countsIndia))

# Check that names now match exactly
all(colnames(countsIndia) == rownames(India_metadata))

# --- check sample names and order ---
if (!all(colnames(countsIndia) %in% rownames(India_metadata))) {
  stop("Mismatch: some count samples are missing in metadata. Check sample names.")
}
# reorder metadata to match count columns exactly
India_metadata <- India_metadata[colnames(countsIndia), , drop = FALSE]
stopifnot(all(rownames(India_metadata) == colnames(countsIndia)))

# --- ensure integer counts for ComBat_seq ---
counts_mat <- as.matrix(countsIndia)
# round to nearest integer if needed, and coerce to integer
if (!is.integer(counts_mat)) counts_mat <- round(counts_mat)
storage.mode(counts_mat) <- "integer"

# --- optional: quick PCA before batch-correction to inspect batches ---
# library(vst / pca) if desired

# --- ComBat_seq: preserve group effects (full_mod = TRUE) ---
combatcounts <- ComBat_seq(counts_mat,
                           batch = India_metadata$Batch,
                           group = India_metadata$Condition,
                           full_mod = TRUE)

# --- sanity check: dims & colnames ---
stopifnot(identical(dim(combatcounts), dim(counts_mat)))
stopifnot(all(colnames(combatcounts) == rownames(India_metadata)))

# --- build DESeqDataSet from combat-corrected counts ---
dds_from_matrix <- DESeqDataSetFromMatrix(countData = combatcounts,
                                          colData = India_metadata,
                                          design = ~ Condition + Age + Gender)

# --- filter low count genes ---
rowsums <- rowSums(counts(dds_from_matrix))
keep <- rowsums >= 10
ddsIndia_filtered <- dds_from_matrix[keep, ]

cat("Genes before filter:", nrow(dds_from_matrix), "after filter:", nrow(ddsIndia_filtered), "\n")

# --- now safe to run vst / DESeq etc ---
vsd_combat <- vst(ddsIndia_filtered, blind = TRUE)
plotPCA(vsd_combat, intgroup = "Condition")
ddsIndia_filtered$Condition <- relevel(ddsIndia_filtered$Condition, ref = "Healthy")
levels(ddsIndia_filtered$Condition)

dds_ddsIndia_filtered <- DESeq(ddsIndia_filtered)
res <- results(dds_ddsIndia_filtered, alpha = 0.05)
dds_modified_ressevere <- results(dds_ddsIndia_filtered, contrast = c("Condition", "Asymptomatic", "Healthy"), alpha = 0.05)
summary (dds_modified_ressevere)


dds_modified_resmild <- results(dds_ddsIndia_filtered, contrast = c("Condition", "Mild", "Healthy"), alpha = 0.05)
summary (dds_modified_resmild)

# Convert to dataframe
sev_df <- as.data.frame(dds_modified_ressevere)

# Filter significant genes (padj < 0.05)
sev_sig <- subset(sev_df, padj < 0.05)

# Convert to dataframe
dds_modified_resseverevshealthy_df <- as.data.frame(dds_modified_ressevere)

# Filter significant genes (padj < 0.05)
severemild_sig <- subset(dds_modified_resseverevshealthy_df, padj < 0.05)

# Save full table of significant genes
write.table(
  severemild_sig,
  file = "C:/COVID19_Transcriptomics_DB/Tables/India/Differential Expression Analysis/significant_genes_asymptomatic_vs_healthy_padj0.05.txt",
  sep = "\t",
  quote = FALSE,
  row.names = TRUE
)

library(clusterProfiler)
library(org.Hs.eg.db)
library(enrichplot)
India_gene <- read.table("C:/COVID19_Transcriptomics_DB/Tables/India/Differential Expression Analysis/significant_genes_asymptomatic_vs_healthy_padj0.05.txt",
                         header = TRUE,
                         sep = "\t")
View(India_gene)
library(dplyr)

India_gene$Geneid <- rownames(India_gene)
colnames(India_gene)
head(India_gene$Geneid)
genes <- India_gene$Geneid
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
write.csv(
  as.data.frame(ego_simplified),
  "C:/COVID19_Transcriptomics_DB/Tables/India/GO/Asymptomatic_vs_Healthy/GO_results_cleanasymptomaticvshealthy.csv",
  row.names = FALSE
)
#Gene map
library(tidyr)
library(dplyr)

go_df <- as.data.frame(ego_simplified)

go_gene_map <- go_df %>%
  separate_rows(geneID, sep = "/") %>%
  rename(GO_ID = ID, Gene = geneID)

write.csv(go_gene_map, "C:/COVID19_Transcriptomics_DB/Tables/India/GO/Asymptomatic_vs_Healthy/GO_gene_mapasymptomaticvshealthy.csv", row.names = FALSE)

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
    axis.text.y = element_text(size = 22, face = "bold"),  # smaller text
    axis.text.x = element_text(size = 22),
    axis.title = element_text(size = 24, face = "bold"),
    legend.title = element_text(size = 20, face = "bold"),
    legend.text = element_text(size = 16),
    # Increase left margin for long labels
    plot.margin = margin(5.5, 5.5, 5.5, 120)
  )

# 🔥 Increase WIDTH (most important for single-line labels)
tiff("C:/COVID19_Transcriptomics_DB/Plots/India/GO/Asymptomatic_vs_Healthy/GO_barplot_Asymptomatic_vs_Healthy.tiff",
     width = 15,   # <-- key change
     height = 20,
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
    axis.text.y = element_text(size = 24, face = "bold", lineheight = 1.1),
    axis.text.x = element_text(size = 24),
    axis.title = element_text(size = 26, face = "bold"),
    legend.title = element_text(size = 22, face = "bold"),
    legend.text = element_text(size = 18),
    
    # balanced spacing (no excessive left gap)
    plot.margin = margin(3, 21, 5.5, 30)
  )

# -----------------------------
# 3. Save as high-quality TIFF
# -----------------------------
tiff("C:/COVID19_Transcriptomics_DB/Plots/India/GO/Asymptomatic_vs_Healthy/GO_dotplot_asymptomatic_vs_healthy.tiff",
     width = 18,
     height = 21,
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
  cex_category = 3.6,
  cex_label_category = 1.3,   # BIGGER text (try 5–8),
  cex_line = 0.6,
  min_edge = 0.3            # 🔥 remove weak connections
) +
  theme_bw() +
  theme(
    plot.title = element_text(size = 22, face = "bold"),
    legend.title = element_text(size = 18, face = "bold"),
    legend.text = element_text(size = 16),
    plot.margin = margin(10, 10, 10, 10)
  ) 

# ===============================
# 5. Save as 600 DPI TIFF
# ===============================
tiff("C:/COVID19_Transcriptomics_DB/Plots/India/GO/Asymptomatic_vs_Healthy/GO_enrichment_map_asymptomatic_vs_healthy.tiff",
     width = 15,
     height = 12,
     units = "in",
     res = 600,
     compression = "lzw")   # journal-friendly

print(p_map)

dev.off()

#ctne plot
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

geneList <- India_gene$log2FoldChange

# 🔥 FIX: use ENTREZ IDs instead of rownames
names(geneList) <- gene_df$ENTREZID

# remove NA values
geneList <- na.omit(geneList)

# remove duplicate ENTREZ IDs (important)
geneList <- geneList[!duplicated(names(geneList))]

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
  guides(
    colour = guide_legend(override.aes = list(size = 6)),   # 🔥 makes legend bold
    size = guide_legend(override.aes = list(size = 6))           # 🔥 bigger dots in legend
  ) +
  theme_bw() +
  theme(
    legend.title = element_text(size = 16, face = "bold"),
    legend.text = element_text(size = 14)
  ) 

# ===============================
# 5. Save as 600 DPI TIFF
# ===============================
tiff("C:/COVID19_Transcriptomics_DB/Plots/India/GO/Asymptomatic_vs_Healthy/GO_cnetplot_asymptomatic_vs_healthy.tiff",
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
tiff("C:/COVID19_Transcriptomics_DB/Plots/USA/GO_expression_heatmap_severe_vs_mild.tiff",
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