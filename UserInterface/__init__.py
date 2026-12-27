import tkinter as tk
from tkinter import messagebox
from sqlite3 import Error
from ApplicationLogic import SKILLS, MASTERY

INK, TEAL, DIM, BG = "#15294b", "#00756b", "#485e79", "#eef3fa"
MINT, BLUE, GOLD, WHITE = "#dff7ef", "#e6eeff", "#ffda88", "#ffffff"
NAMES = dict(zip(SKILLS, ("الجمع", "الطرح", "الضرب", "القسمة")))
LESSONS = {
    "Addition": ("اجمع الكميتين", "معك ثمانية أقلام وأخذت خمسة أخرى. أضف اثنين أولًا لتصل إلى عشرة، ثم أضف الثلاثة الباقية.", "8 + 5 = 10 + 3 = 13"),
    "Subtraction": ("اطرح على خطوتين", "لديك خمس عشرة كرة. أعطيت صديقك سبعًا. اطرح خمسًا لتصل إلى عشرة، ثم اطرح اثنتين.", "15 − 7 = 10 − 2 = 8"),
    "Multiplication": ("كرّر المجموعات المتساوية", "على كل طاولة ثلاثة كتب. لحساب عدد الكتب على أربع طاولات، اجمع العدد ثلاثة أربع مرات.", "4 × 3 = 3 + 3 + 3 + 3 = 12"),
    "Division": ("وزّع بالتساوي", "وزّع أربعًا وعشرين تفاحة على ستة أطباق بالتساوي. يحصل كل طبق على أربع تفاحات. تحقّق بالضرب.", "24 ÷ 6 = 4      •      6 × 4 = 24")
}


def box(parent, bg=None, **kw):
    return tk.Frame(parent, bg=bg or parent["bg"], **kw)


def text(parent, value, size=12, color=INK, bold=False, **kw):
    return tk.Label(parent, text=value, bg=parent["bg"], fg=color,
                    font=("Tahoma", size, "bold" if bold else "normal"),
                    justify="right", **kw)


def btn(parent, title, action, bg=TEAL, fg=WHITE):
    b = tk.Button(parent, text=title, command=action, bg=bg, fg=fg, bd=0,
                  relief="flat", activebackground=GOLD, activeforeground=INK,
                  cursor="hand2", padx=16, pady=9, font=("Tahoma", 11, "bold"))
    b.bind("<Enter>", lambda e: b.config(bg=GOLD, fg=INK))
    b.bind("<Leave>", lambda e: b.config(bg=bg, fg=fg))
    return b


def meter(parent, percent, color=TEAL):
    track = box(parent, "#dce5ef", height=8)
    track.pack(fill="x", pady=6)
    box(track, color).place(relx=1, anchor="ne", relwidth=percent/100, relheight=1)


class UserInterfaceFacade:
    def __init__(self, root, logic):
        self.root, self.logic = root, logic
        root.title("EduBridge   |   جسر التعلّم")
        root.tk.call("tk", "scaling", 1.33)
        root.geometry("940x650")
        root.minsize(800, 590)
        root.configure(bg=BG)
        self.auth()

    def clear(self):
        self.root.unbind("<Return>")
        for widget in self.root.winfo_children():
            widget.destroy()
        self.body = box(self.root, WHITE)
        self.body.pack(fill="both", expand=True, padx=20, pady=18)

    def auth(self, new=False):
        self.logic.logout()
        self.clear()
        art = box(self.body, INK, padx=24, pady=28)
        art.place(relwidth=.42, relheight=1)
        text(art, "EduBridge", 23, WHITE, True).pack(anchor="w")
        c = tk.Canvas(art, bg=INK, width=270, height=195, highlightthickness=0)
        c.pack(pady=22)
        for i, sign in enumerate(["+", "−", "×", "÷"]):
            x, y = 36+i*65, 145-i*32
            c.create_rectangle(x-27, y, x+27, 191, fill="#254568", outline="")
            c.create_oval(x-27,y-27,x+27,y+27,fill=[GOLD,"#8eddd3","#a6bfff","#5ce5bc"][i],outline="")
            c.create_text(x,y,text=sign,font=("Arial",25,"bold"),fill=INK)
        text(art, "خطوة بخطوة", 20, GOLD, True).pack(anchor="e")
        text(art, "أتقن الحساب بطريقتك", 15, WHITE, True).pack(anchor="e", pady=10)
        text(art, "اكتشف مستواك، وتدرّب على ما تحتاجه،\nوشاهد كيف يتحسّن أداؤك.", 11, "#c3d8ec").pack(anchor="e")
        form = box(self.body, padx=32)
        form.place(relx=.42, rely=.5, anchor="w", relwidth=.58)
        text(form, "حساب طالب جديد" if new else "أهلًا بعودتك", 21, INK, True).pack(anchor="e")
        text(form, "حسابك ونتائجك محفوظة على هذا الجهاز فقط", 10, DIM).pack(anchor="e", pady=5)
        def field(title, hidden=False):
            text(form, title, 10, DIM, True).pack(anchor="e", pady=(8,3))
            w = tk.Entry(form, justify="right", font=("Tahoma",14), bg=BG, relief="flat",
                         highlightthickness=1, highlightbackground="#cddaea", highlightcolor=TEAL,
                         show="●" if hidden else "")
            w.pack(fill="x", ipady=5)
            return w
        if new:
            name = field("الاسم الأول")
        user = field("اسم المستخدم")
        password = field("كلمة المرور   •   ٨ رموز على الأقل" if new else "كلمة المرور", True)
        if new:
            repeat = field("تأكيد كلمة المرور", True)
        (name if new else user).focus_set()
        warning = text(form, "", 10, "#a83823", wraplength=340)
        warning.pack(anchor="e", pady=5)
        def submit():
            try:
                if new:
                    if password.get() != repeat.get():
                        raise ValueError("كلمتا المرور غير متطابقتين")
                    self.logic.register(user.get(), password.get(), name.get())
                else:
                    self.logic.login(user.get(), password.get())
            except ValueError as err:
                warning.config(text=str(err))
                return
            except Error:
                warning.config(text="تعذّر فتح الحساب، تحقق من صلاحية الحفظ")
                return
            self.showMainScreen()
        btn(form, "إنشاء الحساب والبدء" if new else "تسجيل الدخول", submit).pack(fill="x")
        btn(form, "لدي حساب بالفعل" if new else "إنشاء حساب طالب", lambda: self.auth(not new), MINT, TEAL).pack(fill="x", pady=8)
        self.root.bind("<Return>", lambda e: submit())

    def page(self, title, hint, home=False):
        self.clear()
        bar = box(self.body, INK, padx=16, pady=10)
        bar.pack(fill="x")
        text(bar, "EduBridge", 16, WHITE, True).pack(side="right")
        text(bar, self.logic.name, 11, "#a2eadb").pack(side="right", padx=18)
        btn(bar, "تسجيل الخروج", self.auth, "#294466").pack(side="left")
        if not home:
            btn(bar, "الرئيسية", self.showMainScreen, MINT, TEAL).pack(side="left", padx=8)
        self.panel = p = box(self.body, padx=26, pady=14)
        p.pack(fill="both", expand=True)
        text(p, title, 19, INK, True).pack(anchor="e")
        text(p, hint, 11, DIM).pack(anchor="e", pady=(4,12))
        return p

    def showMainScreen(self):
        scores = self.logic.getProgress()[1]
        path = self.logic.getLearningPath()
        p = self.page("أهلًا، " + self.logic.name, "الرياضيات     /     المهارات الأساسية", True)
        if not scores:
            card = box(p, MINT, padx=20, pady=16)
            card.pack(fill="x")
            text(card, "لنكتشف مستواك أولًا", 16, TEAL, True).pack(anchor="e")
            text(card, "١٦ سؤالًا دون مؤقّت. أجب عن أربعة أسئلة لكل مهارة لتحديد دروسك.").pack(anchor="e", pady=8)
            btn(card, "ابدأ اختبار تحديد المستوى", self.showAssessment).pack(anchor="e")
            for i, line in enumerate(["أجب عن أسئلة الجمع والطرح والضرب والقسمة", "افتح الدرس المقترح واقرأ المثال", "أجب عن ثلاثة أسئلة من أربعة بشكل صحيح لإتقان المهارة"], 1):
                text(p, line + "    ◀    " + str(i), 12, DIM).pack(anchor="e", pady=9)
            return
        self.results(scores)
        actions = box(p)
        actions.pack(fill="x", pady=12)
        btn(actions, "تابع تعلّم " + NAMES[path[0]] if path else "راجع الدروس", self.showLearningPath).pack(side="right")
        btn(actions, "تقدّمي", self.showProgress, MINT, TEAL).pack(side="right", padx=8)
        btn(actions, "إعادة الاختبار", self.retake, BLUE, INK).pack(side="left")

    def retake(self):
        if messagebox.askyesno("إعادة الاختبار", "عند تسليم الاختبار الجديد ستبدأ خطة جديدة من نتائجه. هل تريد المتابعة؟"):
            self.showAssessment()

    def results(self, scores):
        for skill, value in scores.items():
            ok = value >= MASTERY
            r = box(self.panel, "#f4f7fb", padx=14, pady=9)
            r.pack(fill="x", pady=4)
            text(r, NAMES[skill], 12, INK, True, width=10).pack(side="right")
            text(r, "متقن" if ok else "يحتاج تدريبًا", 11, TEAL if ok else "#995208", True, width=13).pack(side="left")
            text(r, f"{value}%", 12, INK, True, width=7).pack(side="left")
            meter(r, value, TEAL if ok else "#ec982f")

    def showAssessment(self):
        AssessmentView(self, self.logic.assessment.startAssessment())

    def showLearningPath(self):
        LearningPathView(self)

    def showProgress(self):
        ProgressView(self)


class AssessmentView:
    practice = False

    def __init__(self, app, items):
        self.app, self.items = app, items
        self.answers = [tk.StringVar(app.root) for _ in items]
        self.displayQuestions(0)

    def displayQuestions(self, start):
        app = self.app
        title = "تدريب" if self.practice else f"تحديد المستوى    •    المرحلة {start//4+1} من 4"
        p = app.page(title + "    |    " + NAMES[self.items[start].skill],
                     "اكتب الناتج في المربع بجانب كل مسألة. يمكنك استخدام الأرقام ١٢٣ أو 123")
        meter(p, 100*(start+4)/len(self.items))
        fields = []
        for i in range(start,start+4):
            r = box(p, BG, padx=22, pady=7)
            r.pack(fill="x", pady=4)
            text(r, self.items[i].text+" =", 16, INK, True, width=12).pack(side="left")
            entry = tk.Entry(r, textvariable=self.answers[i], width=8, justify="center",
                             font=("Tahoma",15), relief="flat", highlightthickness=1,
                             highlightbackground="#bdcada", highlightcolor=TEAL)
            entry.pack(side="left", ipady=3)
            text(r, "السؤال " + str(i+1), 11, DIM, True).pack(side="right")
            fields.append(entry)
        fields[0].focus_set()
        warning = text(p, "", 10, "#a83823")
        warning.pack(anchor="e", pady=4)

        def submit():
            for j, field in enumerate(fields):
                value = field.get().strip()
                if not value.isdecimal() or len(value)>6:
                    warning.config(text=f"اكتب عددًا صحيحًا من ٦ خانات أو أقل في السؤال {start+j+1}")
                    field.focus_set()
                    return
            if start+4 < len(self.items):
                self.displayQuestions(start+4)
                return
            answers = [int(v.get()) for v in self.answers]
            save = app.logic.submitPractice if self.practice else app.logic.submitAssessment
            try:
                scores, path = save(self.items, answers)
            except (Error, ValueError):
                warning.config(text="تعذّر حفظ الإجابات. حاول مرة أخرى")
                return
            hint = "الدرس المقترح الآن هو " + NAMES[path[0]] if path else "أحسنت! أتقنت المهارات الأربع. يمكنك الآن مراجعة أي درس."
            panel = app.page("نتيجة التدريب" if self.practice else "نتائج اختبار تحديد المستوى", hint)
            app.results(scores)
            if self.practice:
                for q, a in zip(self.items, answers):
                    r = box(panel, MINT if a == q.answer else "#fff3df", padx=16, pady=5)
                    r.pack(fill="x", pady=3)
                    text(r, f"{q.text} = {q.answer}", 13, INK, True).pack(side="left")
                    text(r, "إجابة صحيحة" if q.answer == a else f"إجابتك {a}   •   راجع الحل", 11, INK).pack(side="right")
            btn(panel, "افتح مساري التعليمي", app.showLearningPath).pack(anchor="e", pady=10)

        btn(p, "التالي" if start+4<len(self.items) else "تسليم الإجابات", submit).pack(side="right", anchor="n")
        if start:
            btn(p, "السابق", lambda: self.displayQuestions(start-4), BLUE, INK).pack(side="left", anchor="n")
        for j, field in enumerate(fields[:-1]):
            field.bind("<Return>", lambda e, nxt=fields[j+1]: (nxt.focus_set(), "break")[1])
        fields[-1].bind("<Return>", lambda e: submit())


class PracticeView(AssessmentView):
    practice = True


class LearningPathView:
    def __init__(self, app):
        self.app = app
        path = app.logic.getLearningPath()
        p = app.page("مساري التعليمي", "هذه المهارات تحتاج إلى تدريب. ابدأ بالدرس الموصى به." if path else "أتقنت كل المهارات! اختر درسًا للمراجعة.")
        for i, skill in enumerate(path or SKILLS):
            first = bool(path) and i == 0
            title = NAMES[skill] + ("     •     ابدأ هنا" if first else "     •     افتح الدرس")
            btn(p, title, lambda s=skill: self.openLesson(s), TEAL if first else MINT, WHITE if first else TEAL).pack(fill="x", pady=6)
        text(p, "تتحدّث الخطة بعد كل تدريب بحسب آخر نتيجة لك في المهارة", 10, DIM).pack(anchor="e", pady=8)

    def openLesson(self, skill):
        title, example, equation = LESSONS[skill]
        p = self.app.page("درس " + NAMES[skill], title)
        card = box(p, MINT, padx=20, pady=20)
        card.pack(fill="x")
        text(card, example, 14, INK, wraplength=620).pack(anchor="e")
        text(card, equation, 21, TEAL, True).pack(pady=16)
        text(p, "هدفك ثلاث إجابات صحيحة من أربع. ستظهر الحلول بعد التسليم.", 11, DIM).pack(anchor="e", pady=14)
        btn(p, "ابدأ التدريب", lambda: PracticeView(self.app, self.app.logic.practice.loadPractice(skill))).pack(side="right", anchor="n")
        btn(p, "العودة إلى المسار", self.app.showLearningPath, BLUE, INK).pack(side="left", anchor="n")


class ProgressView:
    def __init__(self, app):
        initial, current = app.logic.getProgress()
        p = app.page("تقدّمي", "قارن آخر اختبار تحديد مستوى بأحدث نتيجة لكل مهارة. حد الإتقان ٧٥٪.")
        def row(values, header=False):
            r = box(p, INK if header else BG, pady=9)
            r.pack(fill="x", pady=3)
            for v in values:
                text(r, v, 11, WHITE if header else INK, True, width=14).pack(side="right", expand=True)
        row(["المهارة", "الاختبار", "الآن", "التغيّر"], True)
        for s in SKILLS:
            delta = current[s]-initial[s]
            change = ("تحسّن " if delta>0 else "تراجع ") + str(abs(delta)) + " نقطة" if delta else "دون تغيير"
            row([NAMES[s], f"{initial[s]}%", f"{current[s]}%", change])
        btn(p, "مساري التعليمي", app.showLearningPath).pack(anchor="e", pady=10)

