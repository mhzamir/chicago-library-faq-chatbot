"""Evaluate chatbot accuracy on sample questions with known answers."""

from chatbot import LibraryFAQChatbot, load_entries

TEST_CASES = [
    ("How do I renew my Chicago Public Library books?", "Chicago Public Library"),
    ("Why can't I renew a title at CPL?", "Chicago Public Library"),
    ("How many eBooks can I borrow from CPL?", "Chicago Public Library"),
    ("How can I chat with a UIC librarian?", "University of Illinois Chicago Library"),
    ("Can I book a study room at UIC?", "University of Illinois Chicago Library"),
    ("Can visitors use UChicago Library?", "University of Chicago Library"),
    ("How do I contact Dominican library?", "Dominican University Rebecca Crown Library"),
    ("Can I reserve a study room at DePaul?", "DePaul University Library"),
    ("How does interlibrary loan work at Northwestern?", "Northwestern University Libraries"),
    ("What are Loyola library hours?", "Loyola University Chicago Libraries"),
    ("How do I print at Columbia College library?", "Columbia College Chicago Library"),
    ("Can the public use City Colleges libraries?", "City Colleges of Chicago Libraries"),
    ("How do I renew Concordia library items?", "Concordia University Chicago Library"),
]


def main() -> None:
    bot = LibraryFAQChatbot(load_entries())
    correct = 0
    for question, expected_library in TEST_CASES:
        results = bot.ask(question, top_k=1)
        got = results[0]["library"] if results else "NONE"
        ok = got == expected_library
        correct += ok
        print(f"{'PASS' if ok else 'FAIL'} | {question} -> {got}")
    print(f"\nAccuracy: {correct}/{len(TEST_CASES)} = {correct / len(TEST_CASES):.0%}")


if __name__ == "__main__":
    main()
