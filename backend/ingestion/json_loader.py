import json
import os


def load_json_data(file_path: str) -> list[dict]:
    """Load JSON file and convert entries into text chunks"""
    chunks = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        filename = os.path.basename(file_path)

        if isinstance(data, list):
            # Create summary chunk
            summary = f"Dataset: {filename}\nTotal Entries: {len(data)}\n"
            if len(data) > 0:
                summary += f"Fields: {', '.join(data[0].keys())}\n"
            chunks.append({
                "content": summary,
                "page": 0,
                "source": filename
            })

            # Each entry becomes a chunk
            for i, entry in enumerate(data):
                content = f"Entry from {filename} (#{i+1}):\n\n"
                content += flatten_json(entry)
                chunks.append({
                    "content": content,
                    "page": i + 1,
                    "source": filename
                })
        elif isinstance(data, dict):
            content = f"Data from {filename}:\n\n"
            content += flatten_json(data)
            chunks.append({
                "content": content,
                "page": 1,
                "source": filename
            })

    except Exception as e:
        print(f"Error loading JSON {file_path}: {e}")

    return chunks


def flatten_json(obj, prefix="") -> str:
    """Flatten nested JSON into readable text"""
    lines = []
    if isinstance(obj, dict):
        for key, value in obj.items():
            full_key = f"{prefix}.{key}" if prefix else key
            if isinstance(value, (dict, list)):
                lines.append(flatten_json(value, full_key))
            else:
                lines.append(f"{full_key}: {value}")
    elif isinstance(obj, list):
        if all(isinstance(item, str) for item in obj):
            lines.append(f"{prefix}: {', '.join(obj)}")
        else:
            for i, item in enumerate(obj):
                lines.append(flatten_json(item, f"{prefix}[{i}]"))
    else:
        lines.append(f"{prefix}: {obj}")
    return "\n".join(lines)
