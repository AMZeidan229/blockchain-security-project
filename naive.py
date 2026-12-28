import time


class NaiveLedger:
    """A plain list of grade entries: no hashes, no signatures, no proof-of-work."""

    def __init__(self):
        self.entries = []

    def add_entry(self, student, grade):
        # accepts anything, from anyone, without any check
        self.entries.append({
            "index": len(self.entries),
            "timestamp": time.time(),
            "student": student,
            "grade": grade,
        })

    def validate(self):
        # there is nothing to check, so it can never find a problem
        return True, None, "ok"
