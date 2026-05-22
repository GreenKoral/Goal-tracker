class Note:
    def __init__(self, text, progress_at_time, date):
        self.text = text
        self.progress_at_time = progress_at_time
        self.date = date

    def to_dict(self):
        return {
            "text": self.text,
            "progress_at_time": self.progress_at_time,
            "date": self.date
        }

class Goal:
    def __init__(self, name, deadline, goal_class, progress=0, notes=None, id=None):
        self.id = id
        self.name = name
        self.deadline = deadline
        self.goal_class = goal_class
        self.progress = progress
        self.notes = notes if notes else []

    def is_completed(self):
        return self.progress >= 100

    def add_note(self, note):
        self.notes.append(note)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "deadline": self.deadline,
            "class": self.goal_class,
            "progress": self.progress,
            "notes": [note.to_dict() for note in self.notes]
        }