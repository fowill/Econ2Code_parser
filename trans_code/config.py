"""Configuration values shared across the trans_code package."""

from __future__ import annotations

from pathlib import Path

# === OpenAI proxy configuration ===
API_KEY: str = "sk-JRekS6oXIlFa3pzc712fB92eEbB84940A681E630660a483d"  # Replace with a valid key before running.
BASE_URL: str = "https://api.shubiaobiao.cn/v1/"
MODEL_NAME: str = "gpt-4o-mini"

# === Prompt / table configuration ===
TABLE_HEADER: str = (
    "table_id,panel_id,column_id,row_order,row_type,paper_var_name,data_var_name,"
    "stat_scope,coef,std_err,t_stat,p_value,stars,n_obs,r2,adj_r2,fit_stat_name,"
    "fit_stat_value,depvar_paper,depvar_data,estimator,controls_note,fe_note,sample_note"
)

# === File-system configuration ===
PAPER_ROOT: Path = Path(".")
TABLES_DIR: Path = PAPER_ROOT / "tables"
DATA_DIR: Path = PAPER_ROOT / "data"
CODE_DIR: Path = PAPER_ROOT / "code"
LOG_FILE: Path = PAPER_ROOT / "trans_code" / "trans_log.txt"

TABLE_IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg")
NON_TABLE_KEYWORDS = ("fig", "figure", "appendix")

# Limit for how many variable names / snippets are embedded in prompts.
MAX_VARIABLE_SUMMARY_CHARS = 5000
MAX_SNIPPET_CHARS = 6000
