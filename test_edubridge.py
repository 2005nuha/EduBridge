import unittest
import tkinter as tk
from pathlib import Path
from uuid import uuid4
from Database import DatabaseFacade
from ApplicationLogic import ApplicationLogicFacade
from UserInterface import UserInterfaceFacade


class Tests(unittest.TestCase):
    def setUp(self):
        self.path = Path.cwd() / (uuid4().hex + ".db")
        self.addCleanup(self.path.unlink, missing_ok=True)
        self.db = DatabaseFacade(self.path)
        self.logic = ApplicationLogicFacade(self.db)

    def tearDown(self):
        self.db.closeConnection()

    def test_accounts(self):
        a = self.logic
        a.register("طالب", "test1234", "نهى")
        questions = a.assessment.startAssessment()
        with self.assertRaises(ValueError):
            a.submitAssessment(questions, [])
        answers = [q.answer for q in questions]
        answers[0] += 1
        scores, path = a.submitAssessment(questions, answers)
        self.assertEqual(scores["Addition"], 75)
        self.assertEqual(path, [])
        a.logout()
        with self.assertRaises(PermissionError):
            a.getProgress()
        with self.assertRaises(ValueError):
            a.login("طالب", "wrong")
        with self.assertRaises(ValueError):
            a.register("طالب","test1234","علي")
        a.register("طالب٢", "test1234", "علي")
        self.assertEqual(a.getProgress(), ({},{}))
        self.db.closeConnection()
        self.db = DatabaseFacade(self.path)
        a = ApplicationLogicFacade(self.db)
        a.login("طالب", "test1234")
        self.assertEqual(a.getProgress()[1], scores)

    def test_gui(self):
        root = tk.Tk()
        root.withdraw()
        self.addCleanup(root.destroy)
        app = UserInterfaceFacade(root, self.logic)
        def widgets(parent):
            for child in parent.winfo_children():
                yield child
                yield from widgets(child)
        def press(name):
            next(w for w in widgets(app.body) if isinstance(w, tk.Button)
                 and w["text"].startswith(name)).invoke()
            root.update_idletasks()
        def fields():
            return [w for w in widgets(app.body) if isinstance(w, tk.Entry)]
        def enter(correct):
            for e in fields():
                a, op, b, _ = e.master.winfo_children()[0]["text"].split()
                a, b = int(a), int(b)
                result = {"+":a+b, "-":a-b, "×":a*b, "÷":a//b}[op]
                e.insert(0, str(result if correct else 999).translate(str.maketrans("0123456789","٠١٢٣٤٥٦٧٨٩")))
        press("إنشاء حساب")
        for w, value in zip(fields(),["نهى","nuha","test1234","test1234"]):
            w.insert(0,value)
        press("إنشاء الحساب")
        press("ابدأ اختبار")
        press("التالي")
        self.assertFalse(self.db.retrieveData(1))
        for i in range(4):
            enter(i<2)
            press("التالي" if i<3 else "تسليم")
        self.assertEqual(self.logic.getLearningPath(), ["Multiplication","Division"])
        for correct in [False,True]:
            press("افتح مساري")
            press("الضرب")
            press("ابدأ التدريب")
            enter(correct)
            press("تسليم")
            self.assertEqual(self.logic.getLearningPath(), ["Division"] if correct else ["Multiplication","Division"])
        press("الرئيسية")
        press("تقدّمي")
        press("تسجيل الخروج")
        for w, value in zip(fields(),["nuha","test1234"]):
            w.insert(0,value)
        press("تسجيل الدخول")
        self.assertEqual(self.logic.getProgress()[1]["Multiplication"], 100)

