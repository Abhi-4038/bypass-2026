import csv, collections
csv.field_size_limit(10**9)
rows = list(csv.reader(open("WLF_Roll_Call.csv")))[1:]
print(collections.Counter(r[0] for r in rows))
# Counter({'sealed': 35, 'archive_data': 7, 'register': 1, 'district': 1, 'archive': 1})
The register row states the scheme openly:
2 / 19
