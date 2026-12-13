# Kelsie Armstrong
# CIS261
#WK10 VIBE

"""Student Grade Calculator.

Student records are stored in student_grades.txt beside this program.
"""

from pathlib import Path


DATA_FILE = Path(__file__).with_name("student_grades.txt")
FIELDS = ("name", "id", "test1", "test2", "test3", "average", "grade")


def calculate_average(test1, test2, test3):
    """Return the mean of three test scores."""
    return (test1 + test2 + test3) / 3


def calculate_grade(average):
    """Convert a numeric average to a letter grade."""
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def make_record(name, student_id, scores):
    """Build a student dictionary and calculate its derived values."""
    average = calculate_average(*scores)
    return {
        "name": name,
        "id": student_id,
        "test1": scores[0],
        "test2": scores[1],
        "test3": scores[2],
        "average": average,
        "grade": calculate_grade(average),
    }


def load_records():
    """Load valid student records, skipping malformed lines."""
    records = []
    seen_ids = set()

    try:
        with DATA_FILE.open("r", encoding="utf-8") as data_file:
            for line_number, line in enumerate(data_file, start=1):
                parts = line.rstrip("\n").split("|")
                if len(parts) != len(FIELDS):
                    print(f"Warning: skipped malformed record on line {line_number}.")
                    continue

                name, student_id = parts[0].strip(), parts[1].strip()
                try:
                    scores = [float(value) for value in parts[2:5]]
                except ValueError:
                    print(f"Warning: skipped invalid scores on line {line_number}.")
                    continue

                if (
                    not name
                    or not student_id
                    or any("|" in value for value in (name, student_id))
                    or any(score < 0 or score > 100 for score in scores)
                    or student_id in seen_ids
                ):
                    print(f"Warning: skipped invalid or duplicate record on line {line_number}.")
                    continue

                records.append(make_record(name, student_id, scores))
                seen_ids.add(student_id)
    except FileNotFoundError:
        print("No existing records found. A new records file will be created when you add a student.")
    except OSError as error:
        print(f"Could not load records: {error}")

    return records


def save_records(records):
    """Save all records using the required pipe-delimited format."""
    try:
        with DATA_FILE.open("w", encoding="utf-8") as data_file:
            for record in records:
                data_file.write(
                    f"{record['name']}|{record['id']}|"
                    f"{record['test1']:.2f}|{record['test2']:.2f}|"
                    f"{record['test3']:.2f}|{record['average']:.2f}|"
                    f"{record['grade']}\n"
                )
    except OSError as error:
        print(f"Could not save records: {error}")
        return False

    return True


def prompt_for_value(prompt):
    """Read a value; return None if the user requests exit."""
    value = input(prompt).strip()
    if value.upper() == "ESC":
        return None
    return value


def prompt_for_score(test_number):
    """Read and validate one score, or return None to exit."""
    while True:
        value = prompt_for_value(f"Enter test {test_number} score (0-100): ")
        if value is None:
            return None
        try:
            score = float(value)
        except ValueError:
            print("Please enter a number from 0 to 100, or type ESC to exit.")
            continue
        if 0 <= score <= 100:
            return score
        print("Score must be between 0 and 100.")


def add_student(records):
    """Prompt for a student and append the record when valid."""
    name = prompt_for_value("Enter student name (or ESC to exit): ")
    if name is None:
        return False
    student_id = prompt_for_value("Enter student ID (or ESC to exit): ")
    if student_id is None:
        return False

    if not name or not student_id or "|" in name or "|" in student_id:
        print("Name and ID must be non-empty and cannot contain '|'.")
        return True
    if any(record["id"] == student_id for record in records):
        print("That student ID already exists. No record was added.")
        return True

    scores = []
    for test_number in range(1, 4):
        score = prompt_for_score(test_number)
        if score is None:
            return False
        scores.append(score)

    record = make_record(name, student_id, scores)
    records.append(record)
    if save_records(records):
        print(f"Added {name}. Average: {record['average']:.2f}, grade: {record['grade']}.")
    else:
        print(f"Added {name} for this session, but the record could not be saved.")
    return True


def display_records(records):
    """Print all records in a readable table."""
    if not records:
        print("There are no student records to display.")
        return

    headers = ("Name", "Student ID", "Test 1", "Test 2", "Test 3", "Average", "Grade")
    rows = [
        (
            record["name"],
            record["id"],
            f"{record['test1']:.2f}",
            f"{record['test2']:.2f}",
            f"{record['test3']:.2f}",
            f"{record['average']:.2f}",
            record["grade"],
        )
        for record in records
    ]
    widths = [
        max(len(header), *(len(row[index]) for row in rows))
        for index, header in enumerate(headers)
    ]
    print(" | ".join(header.ljust(widths[index]) for index, header in enumerate(headers)))
    print("-+-".join("-" * width for width in widths))
    for row in rows:
        print(" | ".join(value.ljust(widths[index]) for index, value in enumerate(row)))


def display_statistics(records):
    """Print the highest, lowest, and class average student averages."""
    if not records:
        print("Statistics are unavailable because there are no student records.")
        return

    highest = max(records, key=lambda record: record["average"])
    lowest = min(records, key=lambda record: record["average"])
    class_average = sum(record["average"] for record in records) / len(records)
    print(f"Highest average: {highest['name']} ({highest['average']:.2f})")
    print(f"Lowest average:  {lowest['name']} ({lowest['average']:.2f})")
    print(f"Class average:   {class_average:.2f}")


def search_students(records):
    """Find students whose names contain the entered text, ignoring case."""
    query = prompt_for_value("Enter a name to search for (or ESC to exit): ")
    if query is None:
        return False
    matches = [
        record for record in records if query.casefold() in record["name"].casefold()
    ]
    if matches:
        display_records(matches)
    else:
        print(f"No students found matching '{query}'.")
    return True


def main():
    records = load_records()
    print("\nStudent Grade Calculator")

    while True:
        print("\n[A]dd student  [L]ist students  [S]tatistics  [F]ind student  [ESC] Exit")
        try:
            command = input("Choose an option: ").strip().upper()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting Student Grade Calculator.")
            return

        if command == "ESC":
            print("Exiting Student Grade Calculator.")
            return
        if command in ("A", "ADD"):
            try:
                if not add_student(records):
                    print("Exiting Student Grade Calculator.")
                    return
            except (EOFError, KeyboardInterrupt):
                print("\nExiting Student Grade Calculator.")
                return
        elif command in ("L", "LIST"):
            display_records(records)
        elif command in ("S", "STATS"):
            display_statistics(records)
        elif command in ("F", "FIND", "SEARCH"):
            try:
                if not search_students(records):
                    print("Exiting Student Grade Calculator.")
                    return
            except (EOFError, KeyboardInterrupt):
                print("\nExiting Student Grade Calculator.")
                return
        else:
            print("Invalid option. Choose A, L, S, F, or ESC.")


if __name__ == "__main__":
    main()