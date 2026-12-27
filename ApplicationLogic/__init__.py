import json
import hashlib
import hmac
import secrets
import sqlite3
import unicodedata
import random
from dataclasses import dataclass
from operator import add, sub, mul, floordiv

SKILLS = ("Addition", "Subtraction", "Multiplication", "Division")
RULES = {
    "Addition": ("+", add),
    "Subtraction": ("-", sub),
    "Multiplication": ("×", mul),
    "Division": ("÷", floordiv)
}
MASTERY = 75


@dataclass(frozen=True)
class Question:
    skill: str
    text: str
    answer: int

    def checkAnswer(self, answer):
        return self.answer == answer


def questions(skills):
    items = []
    for skill in skills:
        sign, operation = RULES[skill]
        for b in random.sample(range(2, 10), 4):
            a = random.randint(2, 12)
            if skill == "Division":
                a *= b
            elif skill == "Subtraction":
                a += b
            items.append(Question(skill, f"{a} {sign} {b}", operation(a, b)))
    return items


class AssessmentController:
    def startAssessment(self):
        return questions(SKILLS)

    def calculateSkillScores(self, items, answers):
        if not items or len(answers) != len(items):
            raise ValueError("Complete every question.")
        try:
            values = [int(str(a).strip()) for a in answers]
        except ValueError:
            raise ValueError("Enter a whole number for every answer.") from None
        groups = {}
        for q, value in zip(items, values):
            groups.setdefault(q.skill, []).append(q.checkAnswer(value))
        return {s: round(100 * sum(g) / len(g)) for s, g in groups.items()}


class PracticeController(AssessmentController):
    def loadPractice(self, skill):
        return questions([skill])


class LearningPathController:
    def generatePath(self, scores):
        # The order places prerequisites before more advanced operations.
        return [s for s in SKILLS if scores[s] < MASTERY]

    def adaptPath(self, scores, latest):
        return self.generatePath({**scores, **latest})


class ProgressController:
    def viewOwnProgress(self, history):
        initial, current = {}, {}
        for row in history:
            scores = json.loads(row["scores"])
            if row["kind"] == "Diagnostic":
                initial, current = scores, scores.copy()
            else:
                current.update(scores)
        return initial, current


class ApplicationLogicFacade:
    def __init__(self, database):
        self.database = database
        self.logout()
        self.assessment = AssessmentController()
        self.practice = PracticeController()
        self.path = LearningPathController()
        self.progress = ProgressController()

    def logout(self):
        self._student = None
        self.name = ""

    @property
    def studentID(self):
        if self._student is None:
            raise PermissionError("سجّل الدخول أولاً")
        return self._student

    @staticmethod
    def key(password, salt):
        return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600000)

    def register(self, user, password, name):
        name = name.strip()
        user = unicodedata.normalize("NFKC", user.strip()).casefold()
        if not 2 <= len(name) <= 24 or not all(c.isalpha() or c == " " for c in name):
            raise ValueError("اكتب اسمك بالحروف فقط من حرفين إلى ٢٤ حرفًا")
        if not 3 <= len(user) <= 24 or not user.isalnum():
            raise ValueError("اسم المستخدم من ٣ إلى ٢٤ حرفًا أو رقمًا دون مسافات")
        if not 8 <= len(password) <= 128 or not password.strip():
            raise ValueError("اختر كلمة مرور من ٨ إلى ١٢٨ رمزًا")
        salt = secrets.token_bytes(16)
        try:
            self._student = self.database.createStudent(user, name, salt, self.key(password, salt))
        except sqlite3.IntegrityError:
            raise ValueError("اسم المستخدم محجوز، جرّب اسمًا آخر") from None
        self.name = name

    def login(self, user, password):
        self.logout()
        row = self.database.findStudent(unicodedata.normalize("NFKC", user.strip()).casefold())
        digest = self.key(password, row["salt"] if row else bytes(16))
        if not row or not hmac.compare_digest(row["digest"], digest):
            raise ValueError("تحقق من اسم المستخدم وكلمة المرور")
        self._student, self.name = row["id"], row["name"]

    def getProgress(self):
        return self.progress.viewOwnProgress(self.database.retrieveData(self.studentID))

    def getLearningPath(self):
        scores = self.getProgress()[1]
        return self.path.generatePath(scores) if scores else []

    def submitAssessment(self, items, answers):
        scores = self.assessment.calculateSkillScores(items, answers)
        if len(items) != 16 or set(scores) != set(SKILLS):
            raise ValueError("A complete diagnostic is required.")
        self.database.insertData(self.studentID, "Diagnostic", json.dumps(scores))
        return scores, self.path.generatePath(scores)

    def submitPractice(self, items, answers):
        current = self.getProgress()[1]
        if not current:
            raise ValueError("Take the diagnostic first.")
        scores = self.practice.calculateSkillScores(items, answers)
        if len(items) != 4 or len(scores) != 1:
            raise ValueError("Complete a single skill activity.")
        updated = self.path.adaptPath(current, scores)
        self.database.insertData(self.studentID, "Practice", json.dumps(scores))
        return scores, updated
