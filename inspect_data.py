import csv

counts = {"ham": 0, "spam": 0}

with open("data/messages.csv", encoding="utf-8", newline="") as file:
    rows = csv.DictReader(file)
    for row in rows:
        label = row["label"]
        counts[label] += 1

print("ham:", counts["ham"])
print("spam:", counts["spam"])
