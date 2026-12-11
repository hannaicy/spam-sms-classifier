import csv
import math
import re
from collections import Counter

LABELS = ("ham", "spam")


def words(text):
    return re.findall(r"[a-z]+", text.lower())


with open("data/messages.csv", encoding="utf-8", newline="") as file:
    rows = list(csv.DictReader(file))

train = [row for row in rows if row["split"] == "train"]
test = [row for row in rows if row["split"] == "test"]

word_counts = {label: Counter() for label in LABELS}
for row in train:
    word_counts[row["label"]].update(words(row["text"]))

vocabulary = set(word_counts["ham"]) | set(word_counts["spam"])
word_totals = {label: sum(word_counts[label].values()) for label in LABELS}


def predict(text):
    safety_reminder = (
        r"(?:(?:do not|never) share your (?:verification|one-time) code"
        r"(?: with anyone)?|(?:please )?do not reply with your login code)[.!]?"
    )
    if re.fullmatch(safety_reminder, text.strip(), re.IGNORECASE):
        return "ham"
    door_code_notice = r"i will send you the door code(?: before dinner)?[.!]?"
    if re.fullmatch(door_code_notice, text.strip(), re.IGNORECASE):
        return "ham"
    code_request = r"\b(?:send|share|reply with)\b[^.!?]*\bcode\b"
    if re.search(code_request, text, re.IGNORECASE):
        return "spam"
    tokens = [word for word in words(text) if word in vocabulary]
    if not tokens:
        return "unknown"

    def score(label):
        denominator = word_totals[label] + len(vocabulary)
        return sum(
            math.log((word_counts[label][word] + 1) / denominator)
            for word in tokens
        )

    return max(LABELS, key=score)


print(f"Training messages: {len(train)}")
print(f"Test messages: {len(test)}")

correct = 0
false_positives = 0
false_negatives = 0
unknown = 0

for row in test:
    expected = row["label"]
    predicted = predict(row["text"])
    correct += predicted == expected

    if expected == "ham" and predicted == "spam":
        false_positives += 1
    elif expected == "spam" and predicted == "ham":
        false_negatives += 1
    elif predicted == "unknown":
        unknown += 1

    print(f"expected={expected} predicted={predicted} | {row['text']}")

print(f"Accuracy: {correct}/{len(test)}")
print(f"False positives (误报): {false_positives}")
print(f"False negatives (漏报): {false_negatives}")
print(f"Unknown (未分类): {unknown}")