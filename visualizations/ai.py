import os, json, openai
import pandas as pd
import numpy as np

SYSTEM_PROMPT = """You are a Python data visualization assistant.
A pandas DataFrame `df` is already available with the dataset.
`plt` (matplotlib.pyplot) and `sns` (seaborn) are already imported.
`OUTPUT_PATH` is the string file path where you must save the figure.

Instructions:
- Write Python code that makes exactly ONE chart.
- Always end with: plt.savefig(OUTPUT_PATH)
- Do not use plt.show().
- Do not include any import statements.
- Do not print or display anything else.
Return ONLY pure code.
"""

def infer_schema(df):
    schema = {}
    for col in df.columns:
        sample_val = None
        if not df[col].dropna().empty:
            sample_val = df[col].dropna().iloc[0]

            # Convert non-JSON types
            if isinstance(sample_val, (np.generic, pd.Timestamp)):
                sample_val = sample_val.item() if hasattr(sample_val, "item") else str(sample_val)
            elif not isinstance(sample_val, (str, int, float, bool, type(None))):
                sample_val = str(sample_val)

        schema[col] = {
            "dtype": str(df[col].dtype),
            "sample": sample_val,
        }
    return json.dumps(schema, default=str)

def generate_plot_code(user_prompt: str, df_schema_json: str) -> str:
    openai.api_key = os.environ.get("OPENAI_API_KEY")
    if not openai.api_key:
        raise RuntimeError("OPENAI_API_KEY is not set")

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"USER PROMPT:\n{user_prompt}\n\nDATA SCHEMA & SAMPLE JSON:\n{df_schema_json}\n\nRemember: df is already defined. Save to OUTPUT_PATH."}
    ]
    response = openai.chat.completions.create(
        model="gpt-4o-mini",
        store=True,
        messages=messages,
        temperature=0.2,
    )
    code = response.choices[0].message.content.strip()
    if code.startswith("```"):
        code = code.split("```", 2)[1]
        if code.startswith("python"):
            code = code[len("python"):].lstrip()
    return code

def summarize_dataset(df):
    prompt = f"Here is a dataset schema:\n{infer_schema(df)}\n\nWrite a concise summary (2-3 sentences) describing what the dataset contains."
    response = openai.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role":"system","content":"You are a data analyst."},
                {"role":"user","content":prompt}],
    )
    return response.choices[0].message.content

    
