"""Reports from visitors (bugs, wrong answers, ideas), saved in Neon for the developer to review.

Read them with:  python src/feedback.py        (newest 20)
                 python src/feedback.py 50     (newest 50)
"""

import sys

KINDS = [
    "Wrong or confusing answer",
    "Unexpected or missing papers",
    "Something broke or showed an error",
    "Slow or stuck",
    "Looks wrong on my screen",
    "Idea or suggestion",
    "Something else",
]
# kinds where the question and answer help, so they are attached by default
ANSWER_KINDS = set(KINDS[:4])

MAX_MESSAGE = 1000
MIN_MESSAGE = 10
MAX_CONTACT = 200
MAX_REPORTS = 5  # per session

TABLE = """
CREATE TABLE IF NOT EXISTS feedback (
  id bigserial PRIMARY KEY,
  created_at timestamptz NOT NULL DEFAULT now(),
  kind text NOT NULL,
  message text NOT NULL,
  contact text,
  question text,
  answer text,
  papers text,
  outcome text
)
"""


def save(kind: str, message: str, contact: str, question: str, answer: str, papers: str, outcome: str) -> int:
    """Store one report and return its id. Empty strings are stored as nothing."""
    import rag  # here, not at the top: the page reads KINDS on first load and shouldn't wait for rag's libraries

    with rag.connect() as db:
        db.execute(TABLE)
        row = db.execute(
            "INSERT INTO feedback (kind, message, contact, question, answer, papers, outcome) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING id",
            (kind, message[:MAX_MESSAGE], contact[:MAX_CONTACT] or None, question[:300] or None,
             answer or None, papers or None, outcome or None),
        ).fetchone()
    return row[0]


def latest(count: int = 20) -> list[tuple]:
    import rag

    with rag.connect() as db:
        db.execute(TABLE)
        return db.execute(
            "SELECT id, created_at, kind, message, contact, question, answer, papers, outcome "
            "FROM feedback ORDER BY id DESC LIMIT %s",
            (count,),
        ).fetchall()


if __name__ == "__main__":
    for id_, at, kind, message, contact, question, answer, papers, outcome in latest(int(sys.argv[1]) if len(sys.argv) > 1 else 20):
        print(f"#{id_}  {at:%Y-%m-%d %H:%M}  {kind}" + (f"  ({contact})" if contact else ""))
        print(f"  {message}")
        if question:
            print(f"  question: {question}")
        if answer:
            print(f"  answer:   {answer}")
        if papers:
            print(f"  papers:   {papers}")
        if outcome:
            print(f"  outcome:  {outcome}")
        print()
