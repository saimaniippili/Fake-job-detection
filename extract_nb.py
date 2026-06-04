import json

with open('fake_job_detection (1).ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)

with open('nb_source_utf8.txt', 'w', encoding='utf-8') as f_out:
    for i, cell in enumerate(nb['cells']):
        f_out.write(f"--- Cell {i} ({cell['cell_type']}) ---\n")
        source = cell.get('source', [])
        if isinstance(source, list):
            f_out.write("".join(source))
        else:
            f_out.write(source)
        f_out.write("\n")
