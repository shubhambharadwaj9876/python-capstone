import random

from models import InvalidAnswerError, recursive_total
from storage import analyze_results, load_questions, save_result, show_rank_list


QUIZ_LENGTH = 15


def get_name():
    while True:
        name = input("Enter your name: ").strip()
        if name and all(part.isalpha() for part in name.split()):
            return name.title()
        print("Please use letters and spaces only.")


def ask_question(question, number):
    print(f"\nQuestion {number} - {question.topic}")
    print(question.show())
    while True:
        answer = input("Your answer: ")
        try:
            return question.check_answer(answer)
        except InvalidAnswerError as error:
            print(error)


def start_quiz():
    name = get_name()
    questions = load_questions()
    random.shuffle(questions)
    selected = questions[:QUIZ_LENGTH]

    marks = []
    topic_scores = {}
    incorrect_topics = set()

    for number, question in enumerate(selected, start=1):
        correct = ask_question(question, number)
        marks.append(1 if correct else 0)
        topic_scores.setdefault(question.topic, [0, 0])
        topic_scores[question.topic][1] += 1

        if correct:
            topic_scores[question.topic][0] += 1
            print("Correct!")
        else:
            incorrect_topics.add(question.topic)
            print("Incorrect.")

    score = recursive_total(marks)
    save_result(name, score, len(selected), topic_scores)
    weak_text = ", ".join(sorted(incorrect_topics, key=lambda topic: topic.lower())) or "None"
    print(f"\n{name}, your score is {score}/{len(selected)} ({score / len(selected) * 100:.1f}%).")
    print(f"Topics to revise: {weak_text}")


def main():
    menu = ("Start quiz", "Show rank list", "Analyze results", "Exit")
    while True:
        print("\n=== QUIZ ENGINE ===")
        for number, item in enumerate(menu, start=1):
            print(f"{number}. {item}")

        choice = input("Choose 1-4: ").strip()
        if choice == "1":
            start_quiz()
        elif choice == "2":
            show_rank_list()
        elif choice == "3":
            analyze_results()
        elif choice == "4":
            print("Thank you for using the Quiz Engine.")
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 4.")


if __name__ == "__main__":
    main()
