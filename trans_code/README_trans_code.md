## trans_code package

This package automates the conversion of paper regression tables (provided as images) into structured CSV files that align with the underlying replication data.

### Features
- Scans `./data` for variable names / labels and `./code` for regression snippets and variable dictionaries.
- Builds detailed prompts for GPT-4o-mini via the shubiaobiao proxy to parse table images located under `./tables`.
- Saves normalized long-format CSVs with both paper variable names and mapped dataset variable names under a configurable output directory (default: `./tables/csv/structured_{raw,mapped}`; per-project: `./tables/csv/<project>/structured_{raw,mapped}`).

### Setup
1. Install Python 3 and the required libraries:
   ```bash
   pip install pandas openai scipy pyreadstat
   ```
   (Install only the libraries relevant to your datasets; `scipy` is needed for `.mat` files.)
2. Edit `trans_code/config.py` and replace `API_KEY` with your shubiaobiao proxy key.

### Running the pipeline
From the paper root (the folder containing `code/`, `data/`, `tables/`, etc.), run:
```bash
python -m trans_code.run_all [--project PROJECT_NAME] [--input INPUT_DIR] [--output OUTPUT_DIR] [--model MODEL_NAME]
# examples:
#   python -m trans_code.run_all --project MS1                     # reads tables/img/MS1, writes tables/csv/MS1/structured_*
#   python -m trans_code.run_all --input ./tables/img/MS1 --output ./tables/csv/MS1 --model gpt-4o --retries 5
#   python trans_code/run_all.py                                   # defaults: input tables/img, output tables/csv
```
- `--project <name>` searches for images under `./tables/img/<name>/` (or the provided `--input` override) and writes outputs to `./tables/csv/<name>/structured_*` (or `--output` override).
- `--input` and `--output` directly override the image source and CSV destination. `structured_raw/` and `structured_mapped/` folders are created inside the chosen output directory.
- `--model` sets the model name (defaults to `config.MODEL_NAME`).
- `--retries` sets how many times to call the model per table if parsing fails (default: 3).

### Outputs
- `OUTPUT_DIR/structured_raw/<table_id>.csv`: normalized tables retaining the original paper variable names and following the Econ2Code Table Schema v1.0 (`table_id,panel_id,column_id,row_order,row_type,paper_var_name,data_var_name,stat_scope,coef,std_err,t_stat,p_value,stars,n_obs,r2,adj_r2,fit_stat_name,fit_stat_value,depvar_paper,depvar_data,estimator,controls_note,fe_note,sample_note`).
- `OUTPUT_DIR/structured_mapped/<table_id>.csv`: same schema but with variables renamed to the mapped dataset names where possible.
- `trans_code/trans_log.txt`: log file capturing progress and any parsing/model issues.
- If GPT output cannot be parsed after the configured retries, the raw response from the last attempt is saved as `OUTPUT_DIR/structured_raw/<table_id>_raw_response.txt` for manual inspection.
