import os
import csv
import matplotlib
matplotlib.use('Agg')  # Headless mode for safety
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from typing import Dict, Any, List

class PaperAssetGenerator:
    """Service to automatically generate publication-quality figures, LaTeX tables, and CSV summaries."""

    def __init__(self, output_dir: str = "C:\\Users\\joant\\.gemini\\antigravity-ide\\brain\\38d87996-c124-47d9-af84-06712a71aa3e\\paper_assets"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def generate_roc_curve(self, y_true: np.ndarray, y_prob: np.ndarray, filename: str = "roc_curve.png"):
        """Plot and save ROC curve."""
        from sklearn.metrics import roc_curve, auc
        fpr, tpr, _ = roc_curve(y_true, y_prob)
        roc_auc = auc(fpr, tpr)

        plt.figure(figsize=(6, 5))
        plt.plot(fpr, tpr, color='darkorange', lw=2, label=f'ROC curve (AUC = {roc_auc:.2f})')
        plt.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--')
        plt.xlim([0.0, 1.0])
        plt.ylim([0.0, 1.05])
        plt.xlabel('False Positive Rate')
        plt.ylabel('True Positive Rate')
        plt.title('Receiver Operating Characteristic (ROC)')
        plt.legend(loc="lower right")
        plt.tight_layout()
        
        path = os.path.join(self.output_dir, filename)
        plt.savefig(path, dpi=300)
        plt.close()
        return path

    def generate_pr_curve(self, y_true: np.ndarray, y_prob: np.ndarray, filename: str = "pr_curve.png"):
        """Plot and save Precision-Recall curve."""
        from sklearn.metrics import precision_recall_curve, auc
        precision, recall, _ = precision_recall_curve(y_true, y_prob)
        pr_auc = auc(recall, precision)

        plt.figure(figsize=(6, 5))
        plt.plot(recall, precision, color='blue', lw=2, label=f'PR curve (AUC = {pr_auc:.2f})')
        plt.xlabel('Recall')
        plt.ylabel('Precision')
        plt.title('Precision-Recall Curve')
        plt.legend(loc="lower left")
        plt.tight_layout()
        
        path = os.path.join(self.output_dir, filename)
        plt.savefig(path, dpi=300)
        plt.close()
        return path

    def generate_confusion_matrix(self, y_true: np.ndarray, y_pred: np.ndarray, filename: str = "confusion_matrix.png"):
        """Plot and save Seaborn heatmap of the confusion matrix."""
        from sklearn.metrics import confusion_matrix
        cm = confusion_matrix(y_true, y_pred)

        plt.figure(figsize=(5, 4))
        sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", cbar=False,
                    xticklabels=["No Readmit", "Readmit"],
                    yticklabels=["No Readmit", "Readmit"])
        plt.xlabel('Predicted Label')
        plt.ylabel('True Label')
        plt.title('Confusion Matrix')
        plt.tight_layout()
        
        path = os.path.join(self.output_dir, filename)
        plt.savefig(path, dpi=300)
        plt.close()
        return path

    def generate_calibration_plot(self, y_true: np.ndarray, y_prob: np.ndarray, filename: str = "calibration_curve.png"):
        """Plot and save calibration curve."""
        from sklearn.calibration import calibration_curve
        prob_true, prob_pred = calibration_curve(y_true, y_prob, n_bins=10)

        plt.figure(figsize=(6, 5))
        plt.plot(prob_pred, prob_true, marker='o', linewidth=1, label='Model')
        plt.plot([0, 1], [0, 1], linestyle='--', color='gray', label='Perfectly Calibrated')
        plt.xlabel('Mean Predicted Probability')
        plt.ylabel('Fraction of Positives')
        plt.title('Calibration Curve')
        plt.legend(loc="lower right")
        plt.tight_layout()

        path = os.path.join(self.output_dir, filename)
        plt.savefig(path, dpi=300)
        plt.close()
        return path

    def generate_shap_summary(self, shap_values: Dict[str, float], filename: str = "shap_summary.png"):
        """Generate static feature importance chart representation of SHAP values."""
        features = list(shap_values.keys())
        values = list(shap_values.values())
        
        # Sort by magnitude
        idx = np.argsort(np.abs(values))
        sorted_features = [features[i] for i in idx]
        sorted_values = [values[i] for i in idx]

        plt.figure(figsize=(6, 4))
        colors = ['red' if v > 0 else 'blue' for v in sorted_values]
        plt.barh(sorted_features, sorted_values, color=colors)
        plt.xlabel('SHAP Attribution Value')
        plt.title('SHAP Feature Importance')
        plt.tight_layout()

        path = os.path.join(self.output_dir, filename)
        plt.savefig(path, dpi=300)
        plt.close()
        return path

    def generate_latex_table(self, model_metrics: Dict[str, Dict[str, float]], filename: str = "metrics_table.tex") -> str:
        """Construct a publication-ready LaTeX tabular mapping model comparison scores."""
        latex = (
            "\\begin{table}[h]\n"
            "\\centering\n"
            "\\caption{Performance Comparison of Readmission Models}\n"
            "\\begin{tabular}{lccccc}\n"
            "\\hline\n"
            "Model & Accuracy & Precision & Recall & F1-Score & ROC-AUC \\\\\n"
            "\\hline\n"
        )
        for m_name, metrics in model_metrics.items():
            latex += (
                f"{m_name.replace('_', ' ').title()} & "
                f"{metrics.get('accuracy', 0.0):.3f} & "
                f"{metrics.get('precision', 0.0):.3f} & "
                f"{metrics.get('recall', 0.0):.3f} & "
                f"{metrics.get('f1_score', 0.0):.3f} & "
                f"{metrics.get('roc_auc', 0.0):.3f} \\\\\n"
            )
        latex += (
            "\\hline\n"
            "\\end{tabular}\n"
            "\\end{table}\n"
        )
        
        path = os.path.join(self.output_dir, filename)
        with open(path, "w") as f:
            f.write(latex)
        return latex

    def export_csv_results(self, model_metrics: Dict[str, Dict[str, float]], filename: str = "metrics.csv") -> str:
        """Export tabular results to a CSV file."""
        path = os.path.join(self.output_dir, filename)
        with open(path, mode="w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Model", "Accuracy", "Precision", "Recall", "F1", "ROC_AUC"])
            for m_name, metrics in model_metrics.items():
                writer.writerow([
                    m_name,
                    metrics.get("accuracy", 0.0),
                    metrics.get("precision", 0.0),
                    metrics.get("recall", 0.0),
                    metrics.get("f1_score", 0.0),
                    metrics.get("roc_auc", 0.0)
                ])
        return path
