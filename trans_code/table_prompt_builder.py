"""Build prompts for sending elicited table images to GPT."""

from __future__ import annotations
from typing import Dict, List
from . import config


def _format_variable_entry(entry: Dict[str, object]) -> str:
    name = entry.get("name", "")
    label = entry.get("label", "")
    samples = entry.get("sample_values", [])
    samples_str = ", ".join(map(str, samples or []))
    if label:
        return f"{name} ({label}) [{samples_str}]"
    return f"{name} [{samples_str}]"


def _summarize_data(data_meta: Dict[str, object]) -> str:
    lines: List[str] = []
    files = data_meta.get("files", [])
    for file_info in files:
        path = file_info.get("path", "")
        fmt = file_info.get("format", "")
        variables = file_info.get("variables", [])[:10]
        var_str = "; ".join(_format_variable_entry(var) for var in variables)
        lines.append(f"{path} ({fmt}): {var_str}")

        summary = "\n".join(lines)
        if len(summary) > config.MAX_VARIABLE_SUMMARY_CHARS:
            break
    return "\n".join(lines) or "No dataset metadata available."


def _summarize_variable_dictionary(code_meta: Dict[str, object]) -> str:
    mappings = code_meta.get("variable_mappings", [])
    if not mappings:
        return "No explicit variable dictionary found."
    entries = []
    for mapping in mappings[:100]:
        paper = mapping.get("paper_name", "")
        data_name = mapping.get("data_name", "")
        entries.append(f"{paper} => {data_name}")
    return "\n".join(entries)


def _summarize_code_snippets(code_meta: Dict[str, object]) -> str:
    snippets = code_meta.get("concatenated_snippets", "")
    if not snippets:
        files = code_meta.get("files", [])
        collected: List[str] = []
        for file_info in files:
            important = file_info.get("important_snippets", [])
            collected.extend(important)
        snippets = "\n".join(collected)
    return snippets[: config.MAX_SNIPPET_CHARS] or "No code snippets found."


def build_table_prompt(table_id: str, data_meta: Dict[str, object], code_meta: Dict[str, object]) -> str:
    """
    Construct table extraction instructions safely WITHOUT any f-string { } ambiguity.
    """

    data_summary = _summarize_data(data_meta)
    dictionary_summary = _summarize_variable_dictionary(code_meta)
    code_snippets = _summarize_code_snippets(code_meta)

    # -------------------------------
    # USE .format() TO AVOID f-string
    # -------------------------------
    template = """
You must extract the table into a strict long-format CSV for benchmark evaluation.
You must obey the unified Econ2Code Table Schema v1.3.

CSV OUTPUT MUST HAVE EXACTLY THESE COLUMNS:

{table_header}

NO extra columns. NO markdown. NO commentary.

=====================================================
A. COEFFICIENT ROW RULES
=====================================================
If a cell contains a regression coefficient:
  - row_type: main_var, control, constant, or portfolio
  - stat_scope: coef_row
  - Fill only: coef, std_err, t_stat, p_value, stars
  - All other numeric fields MUST be empty.

Parentheses interpretation:
  - OLS → parentheses = standard errors
  - Logit/Probit → parentheses = standard errors or z-stats
  - IV 2nd stage → often no SE reported; leave std_err/t_stat blank if absent

Multi-line:
  - First line = coefficient
  - Second line in parentheses = std_err or t_stat

Stars:
  Use exactly: *, **, ***, or empty.

=====================================================
B. row_type DECISION
=====================================================
You DO NOT see the full paper text.
So classify rows using only the table itself:

  - constant → if row label is “Constant” or “Intercept”
  - portfolio → if table is asset-pricing style (rows like Low/High/High-Low)
  - control → if table has explicit “Controls” block
  - main_var → otherwise for non-constant regressors

=====================================================
C. OPTIONAL is_key_var TAGGING
=====================================================
Allowed values:
    "1" or "".

Since paper text is NOT available:
  Only assign "1" if the table itself visually emphasizes the variable.
Otherwise leave is_key_var empty.

=====================================================
D. TIME INDEX TAGGING (time_index)
=====================================================
Examples:
    t
    t-1
    t-2
    t+1
    pre
    post

Rules:
  - Use ONLY visible notation in the variable (e.g., X_(t-1), SHORT_(t-1)).
  - If ambiguous, leave empty.
  - For interactions: if all components share same visible time index, use it.

=====================================================
E. SUMMARY ROWS
=====================================================
row_type = summary
stat_scope = summary_row
Fill only: n_obs, r2, adj_r2

=====================================================
F. FIT STATISTIC ROWS
=====================================================
row_type = fit
stat_scope = fit_row
Fill only: fit_stat_name, fit_stat_value

=====================================================
G. LABEL / HEADER ROWS
=====================================================
row_type: header or note
stat_scope: label_row
All numeric fields empty.

=====================================================
H. PORTFOLIO TABLE RULES
=====================================================
If columns include returns or alphas,
or rows include portfolio buckets like Low, High, High-Low:

  - row_type = portfolio
  - stat_scope = coef_row
  - coef = return/alpha
  - parentheses ALWAYS represent t-stats → put into t_stat
  - std_err MUST remain empty
  - estimator = PortfolioReturn

=====================================================
I. COLUMN-LEVEL METADATA MUST BE CONSISTENT
=====================================================
For each (panel_id, column_id),
the following MUST be identical for all rows:
  depvar_paper, depvar_data, estimator,
  controls_note, fe_note, sample_note.

=====================================================
J. DATA VARIABLE NAME MAPPING
=====================================================
data_var_name MUST come from dataset column names,
variable dictionary, or code.

For interactions:
  If both underlying dataset variables exist:
      X × Y  → x*y
  Else:
      data_var_name = empty

=====================================================
K. NUMERIC FORMATTING
=====================================================
- No commas (2140 not "2,140")
- No parentheses
- Negative signs preserved
- Empty numeric fields MUST be empty strings

=====================================================
L. ONE ROW = ONE CELL
=====================================================

=====================================================
TABLE IDENTIFIER: {table_id}
=====================================================

--- Dataset variable summary ---
{data_summary}

--- Variable dictionary ---
{dictionary_summary}

--- Code snippets ---
{code_snippets}
"""

    final_prompt = template.format(
        table_header=config.TABLE_HEADER,
        table_id=table_id,
        data_summary=data_summary,
        dictionary_summary=dictionary_summary,
        code_snippets=code_snippets
    )

    return final_prompt.strip()
