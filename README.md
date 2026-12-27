![EduBridge — Pick up where learning paused. An open book forms a bridge beneath four arithmetic symbols.](./edubridge.svg)

# EduBridge

**An Arabic-language desktop app that helps learners find a starting point in mathematics after time away from school.**

[Why it matters](#why-it-matters) · [See an example](#one-learner-two-different-needs) · [Run locally](#run-locally) · [Explore the code](#explore-the-code)

## Why it matters

When school is interrupted, a learner may still add and subtract confidently but have missed the lessons that connect multiplication to division. Starting the entire unit again costs time. Picking up at the class's current page can leave the missing skill unnoticed.

EduBridge grew out of a question shaped by disrupted schooling in Gaza. **If a learner has a computer, a short window of electricity and no reliable internet, what can they practise today?**

A short check of four arithmetic skills gives the learner a specific lesson to open. The lesson, worked example and practice questions all run offline. After submission, the result stays on the device so the learner can return to their plan in a later session.

## One learner, two different needs

Imagine a learner who answers **9 of 16** questions correctly. That total alone gives little guidance about where to begin. Breaking it down by skill changes the decision.

| Skill | First check | After practising multiplication | Next step |
| :--- | :---: | :---: | :--- |
| Addition | 4/4 | 4/4 | Mastered |
| Subtraction | 3/4 | 3/4 | Mastered |
| Multiplication | 2/4 | **4/4** | Mastered |
| Division | 0/4 | 0/4 | **Practise next** |

The first plan recommends multiplication followed by division. The learner opens a lesson about four tables with three books on each. The example connects repeated addition to multiplication, **3 + 3 + 3 + 3 = 4 × 3 = 12**. After four correct practice answers, division is the only remaining recommendation.

*Illustrative walkthrough using the app's rules. These scores are an example, not measured learning outcomes.*

## How the learning path works

1. **Check understanding.** Answer four questions per skill without a timer. The Arabic interface accepts both 123 and ١٢٣.
2. **Choose a lesson.** Skills below **75%** appear in a fixed teaching order, from addition through division.
3. **Practise and review.** Submit four answers and compare them with the worked results. The latest score replaces the previous score for that skill.
4. **Track progress.** Compare current scores with the latest diagnostic. Once every skill reaches the threshold, all lessons are available for revision.

> **Teaching note** · A single answer changes a skill score by 25 percentage points. The threshold is a simple rule for choosing practice. Four questions cannot establish lasting mastery or measure the full extent of learning loss.

## Run locally

Use **Python 3.10+** with Tkinter and SQLite on a graphical desktop. No third-party Python packages or online accounts are required. Once Python and the project files are on the device, the learning activities work offline.

Download the [source ZIP](https://github.com/2005nuha/EduBridge/archive/refs/heads/main.zip) and extract it, or clone the repository.

```bash
git clone https://github.com/2005nuha/EduBridge.git
cd EduBridge
python main.py
```

On Windows, you can also open **Start.cmd**. On systems where Python is installed as `python3`, use that command instead. Run `python -m tkinter` to check that Tk opens a window.

**First session** · Create a local student account, complete the diagnostic and open the recommended lesson. Submit your answers before closing the window. Unsubmitted work is temporary. Retaking the diagnostic sets a new baseline.

## Explore the code

| Component | Responsibility |
| :--- | :--- |
| [main.py](./main.py) | Starts the desktop application and closes the database on exit. |
| [UserInterface](./UserInterface/__init__.py) | Presents Arabic forms, lessons, exercises, feedback and progress comparisons. |
| [ApplicationLogic](./ApplicationLogic/__init__.py) | Validates accounts, generates questions, scores answers and updates the learning path. |
| [Database](./Database/__init__.py) | Stores accounts and attempts locally using parameterized SQLite queries. |

The recommendation logic is rule-based. You can follow each decision in `LearningPathController` without a remote service or a trained model.

### Verify the application

Run the [automated tests](./test_edubridge.py) from the project directory on a desktop with Tk support.

```bash
python -m unittest -v
```

The tests use temporary databases. They cover account separation, persistence, the 75% boundary, Arabic digit input and the transition from an unsuccessful practice attempt to an updated learning path.

### Local data and scope

Student records live in `EduBridge_AR.sqlite3` in the operating system user's home directory. Passwords are hashed with PBKDF2-HMAC-SHA256 and individual random salts. The database itself is unencrypted. For demonstrations, use fictional names and unique demo passwords. Keep the database out of public repositories.

This software engineering prototype covers the student journey across four arithmetic skills. Teacher, parent and administrator tools are outside the current release. Classroom evaluation with educators and learners would be needed to assess its educational impact.
