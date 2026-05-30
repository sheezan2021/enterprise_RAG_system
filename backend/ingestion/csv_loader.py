import pandas as pd
import os


def load_csv_data(file_path: str) -> list[dict]:
    """Load CSV file and convert rows into text chunks with metadata"""
    chunks = []
    try:
        df = pd.read_csv(file_path)
        filename = os.path.basename(file_path)

        # Create a summary chunk
        summary = f"Dataset: {filename}\n"
        summary += f"Total Records: {len(df)}\n"
        summary += f"Columns: {', '.join(df.columns.tolist())}\n\n"

        # Add column statistics for numeric columns
        numeric_cols = df.select_dtypes(include=['number']).columns
        if len(numeric_cols) > 0:
            summary += "Summary Statistics:\n"
            for col in numeric_cols:
                summary += f"- {col}: min={df[col].min()}, max={df[col].max()}, mean={df[col].mean():.2f}\n"

        chunks.append({
            "content": summary,
            "page": 0,
            "source": filename,
            "row_range": "summary"
        })

        # Create chunks by grouping rows (5 rows per chunk)
        batch_size = 5
        for i in range(0, len(df), batch_size):
            batch = df.iloc[i:i+batch_size]
            content = f"Records from {filename} (rows {i+1}-{min(i+batch_size, len(df))}):\n\n"
            for _, row in batch.iterrows():
                row_text = " | ".join([f"{col}: {val}" for col, val in row.items()])
                content += row_text + "\n"

            chunks.append({
                "content": content,
                "page": (i // batch_size) + 1,
                "source": filename,
                "row_range": f"{i+1}-{min(i+batch_size, len(df))}"
            })

    except Exception as e:
        print(f"Error loading CSV {file_path}: {e}")

    return chunks
