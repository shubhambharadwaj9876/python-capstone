import csv
import json
from datetime import datetime
from pathlib import Path

from models import make_question


BASE_FOLDER = Path(__file__).parent
QUESTION_FILE = BASE_FOLDER / "questions.json"
RESULT_FILE = BASE_FOLDER / "results.csv"


def load_questions():
    with QUESTION_FILE.open("r", encoding="utf-8") as file:
        question_data = json.load(file)
    return [make_question(item) for item in question_data]


def save_result(name, score, total, topic_scores):
    result = {
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "name": name,
        "score": score,
        "total": total,
        "percentage": round(score / total * 100, 2),
        "topic_scores": json.dumps(topic_scores, separators=(",", ":")),
    }

    with RESULT_FILE.open("a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=result.keys())
        if file.tell() == 0:
            writer.writeheader()
        writer.writerow(result)


def show_rank_list():
    try:
        import pandas as pd
    except ImportError:
        print("Install pandas first: py -m pip install pandas")
        return

    data = pd.read_csv(RESULT_FILE).dropna(subset=["name", "percentage"])
    data = data.drop_duplicates()
    ranking = data.sort_values("percentage", ascending=False).head(10)
    print("\nTOP 10 RESULTS")
    print(ranking[["name", "score", "total", "percentage"]].to_string(index=False))


def analyze_results():
    try:
        import matplotlib.pyplot as plt
        import numpy as np
        import pandas as pd
    except ImportError:
        print("Install analysis libraries first:")
        print("py -m pip install pandas numpy matplotlib")
        return

    data = pd.read_csv(RESULT_FILE)
    data = data.drop_duplicates().dropna(subset=["name", "percentage"])
    if data.empty:
        print("No quiz results are available yet.")
        return

    percentages = data["percentage"].to_numpy()
    average = float(np.mean(percentages))
    highest = float(np.max(percentages))

    topic_rows = []
    for value in data["topic_scores"].dropna():
        scores = json.loads(value)
        for topic, marks in scores.items():
            topic_rows.append({"topic": topic, "correct": marks[0], "asked": marks[1]})

    topics = pd.DataFrame(topic_rows)
    grouped = topics.groupby("topic")[["correct", "asked"]].sum()
    grouped["accuracy"] = grouped["correct"] / grouped["asked"] * 100
    weak_topics = grouped[grouped["accuracy"] < 60].sort_values("accuracy")

    ranking = data.sort_values("percentage", ascending=False).head(10)
    colours = ["#4c78a8", "#f58518", "#54a24b"]
    figure, axes = plt.subplots(1, 3, figsize=(15, 4.5))

    axes[0].hist(percentages, bins=range(0, 111, 10), color=colours[0], edgecolor="white")
    axes[0].set(title="Score Distribution", xlabel="Percentage", ylabel="Students")

    grouped["accuracy"].sort_values().plot(kind="barh", ax=axes[1], color=colours[1])
    axes[1].set(title="Topic-wise Accuracy", xlabel="Accuracy (%)", ylabel="Topic")

    axes[2].bar(ranking["name"], ranking["percentage"], color=colours[2])
    axes[2].set(title="Top 10 Rank List", xlabel="Student", ylabel="Percentage")
    axes[2].tick_params(axis="x", rotation=45)

    figure.tight_layout()
    chart_file = BASE_FOLDER / "quiz_analysis.png"
    figure.savefig(chart_file, dpi=150)
    plt.show()

    weakest = "None below 60%"
    if not weak_topics.empty:
        weakest = ", ".join(weak_topics.index.tolist())
    summary = (
        "QUIZ RESULT INSIGHTS\n"
        f"Records analyzed: {len(data)}\n"
        f"Average score: {average:.2f}%\n"
        f"Highest score: {highest:.2f}%\n"
        f"Weak topics: {weakest}\n"
    )
    (BASE_FOLDER / "insights.txt").write_text(summary, encoding="utf-8")
    print(f"\n{summary}")
    print(f"Chart saved as {chart_file.name}; summary saved as insights.txt")
