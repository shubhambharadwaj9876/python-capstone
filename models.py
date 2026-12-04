class InvalidAnswerError(Exception):
    """Raised when an answer is not one of the allowed choices."""


class Question:
    def __init__(self, question_id, text, topic, correct_answer):
        self.question_id = question_id
        self.text = text
        self.topic = topic
        self._correct_answer = str(correct_answer).strip().lower()

    def show(self):
        return self.text

    def check_answer(self, answer):
        raise NotImplementedError("Child class must check the answer")


class MCQ(Question):
    def __init__(self, question_id, text, topic, correct_answer, options):
        super().__init__(question_id, text, topic, correct_answer)
        self.options = options

    def show(self):
        lines = [self.text]
        for number, option in enumerate(self.options, start=1):
            lines.append(f"  {number}. {option}")
        return "\n".join(lines)

    def check_answer(self, answer):
        try:
            choice = int(answer)
        except ValueError as error:
            raise InvalidAnswerError("Enter an option number.") from error

        if choice < 1 or choice > len(self.options):
            raise InvalidAnswerError(f"Enter a number from 1 to {len(self.options)}.")
        return str(choice) == self._correct_answer


class TrueFalse(Question):
    def check_answer(self, answer):
        cleaned_answer = answer.strip().lower()
        short_answers = {"t": "true", "f": "false"}
        cleaned_answer = short_answers.get(cleaned_answer, cleaned_answer)

        if cleaned_answer not in ("true", "false"):
            raise InvalidAnswerError("Enter true/false or t/f.")
        return cleaned_answer == self._correct_answer


def make_question(data):
    """Create the correct child object from one JSON dictionary."""
    common = (data["id"], data["text"], data["topic"], data["answer"])
    if data["type"] == "mcq":
        return MCQ(*common, data["options"])
    return TrueFalse(*common)


def recursive_total(numbers):
    """Add a list recursively (included to demonstrate recursion)."""
    if not numbers:
        return 0
    return numbers[0] + recursive_total(numbers[1:])
