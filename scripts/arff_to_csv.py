# scripts/arff_to_csv.py

import pandas as pd

def clean_data_line(line):
    return [x.strip() for x in line.split(',')]

def convert_arff_to_csv(input_file, output_file):
    with open(input_file, "r", encoding="utf-8") as f:
        lines = f.readlines()

    headers = []
    data = []
    data_section = False

    for line in lines:
        line = line.strip()

        if not line or line.startswith("%"):
            continue

        if line.lower() == "@data":
            data_section = True
            continue

        if not data_section and line.lower().startswith("@attribute"):
            attr = line.split()[1].strip("'")
            headers.append(attr)

        elif data_section:
            row = clean_data_line(line)
            if len(row) == len(headers):
                data.append(row)

    df = pd.DataFrame(data, columns=headers)
    df = df.replace("?", pd.NA)
    df.to_csv(output_file, index=False)

    return df
