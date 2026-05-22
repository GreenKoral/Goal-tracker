from flask import Flask, render_template, request, redirect, url_for, jsonify
from datetime import datetime
import random
from models import Goal, Note
from database import (
    init_db, get_all_goals, add_goal, update_goal_progress,
    add_note_to_goal, get_shown_achievements,
    add_shown_achievement, save_chat_message, get_chat_history,
    get_goal_by_id
)
import database   

app = Flask(__name__)

init_db()

MOTIVATIONAL_QUOTES = [
    "Small progress every day leads to big results.",
    "It doesn't matter how slowly you go as long as you don't stop.",
    "Goals without a plan are just dreams. Plan and act!",
    "Success is the sum of small efforts repeated day in and day out.",
    "Difficult goals make us stronger. You can do it!",
    "Every step forward is a victory. Appreciate progress, not just the result.",
    "Start now. Perfection can come later.",
]

TIPS = [
    "Break big goals into small steps and update progress every day.",
    "Set realistic deadlines – it helps avoid procrastination.",
    "Add notes to your goals: record difficulties and victories. It motivates!",
    "Use categories (work, personal, household) to balance your life.",
    "Regularly check the achievements page – it inspires you to keep going!",
]

def get_bot_reply(message: str, goals: list) -> str:
    msg = message.lower().strip()
    if not msg:
        return "Please enter a message."

    if any(w in msg for w in ["hello", "hi", "hey", "greetings", "good morning", "good evening"]):
        return "Hello! Glad to see you! How can I help?\n\nI can tell you about the tracker's features, give productivity tips, or show your goal statistics."

    if any(w in msg for w in ["what can you do", "capabilities", "help", "features", "what do you do"]):
        return (
            "Here's what I can do:\n\n"
            "- Explain how to add, delete, or complete a goal\n"
            "- Show your goal statistics\n"
            "- Explain the achievement system\n"
            "- Give productivity and motivation tips\n"
            "- Explain how notes and progress work\n\n"
            "Just ask me anything!"
        )

    if any(w in msg for w in ["add goal", "create goal", "new goal", "how to add"]):
        return (
            "To add a new goal:\n\n"
            "1. Click the 'Add Goal' button in the navigation\n"
            "2. Enter the goal name\n"
            "3. Set a deadline (completion date)\n"
            "4. Choose a category: household, work, or personal\n"
            "5. Click 'Add'\n\n"
            "The goal will appear on the main page!"
        )

    if any(w in msg for w in ["progress", "update", "percent", "how to update"]):
        return (
            "To update goal progress:\n\n"
            "1. Open the main page\n"
            "2. Find the goal\n"
            "3. Enter a number from 0 to 100 in the field under the progress bar\n"
            "4. Click 'Update'\n\n"
            "When progress reaches 100%, the goal automatically completes!"
        )

    if any(w in msg for w in ["complete", "finish", "accomplish", "how to complete"]):
        return (
            "Two ways to complete a goal:\n\n"
            "- Click the 'Complete' button – progress jumps to 100%\n"
            "- Or manually update progress to 100%\n\n"
            "Completed goals move to the 'Completed' section and count toward achievements!"
        )

    if any(w in msg for w in ["delete", "remove", "how to delete"]):
        return (
            "To delete a goal:\n\n"
            "1. Find the goal on the main page\n"
            "2. Click the red 'Delete' button\n\n"
            "Warning: deletion cannot be undone. Deleted goals are not saved."
        )

    if any(w in msg for w in ["note", "notes", "add note", "how to add a note"]):
        return (
            "Notes help you track your journey toward a goal!\n\n"
            "To add a note:\n"
            "1. Find the goal on the main page\n"
            "2. Enter text in the 'Add a note' field\n"
            "3. Click the button\n\n"
            "Each note automatically saves the current progress and date."
        )

    if any(w in msg for w in ["achievement", "reward", "badge", "unlock"]):
        return (
            "Achievements are now split by categories (for 3, 5, and 10 completed goals):\n\n"
            "Household: Homemaker (3), A place for everything (5), No dust exists (10)\n"
            "Work: It's been a hard day's night (3), Working like a dog (5), Sleeping like a log (10)\n"
            "Personal: You're already better! For real! (3), Keep going like that! (5), Here it is, willpower! (10)\n\n"
            "Track your progress on the 'Achievements' page!"
        )

    if any(w in msg for w in ["category", "type", "household", "work", "personal"]):
        return (
            "There are 3 goal categories:\n\n"
            "- Household – chores and home tasks\n"
            "- Work – professional and work goals\n"
            "- Personal – self-development, health, hobbies\n\n"
            "Categories help you keep balance in different areas of life!"
        )

    if any(w in msg for w in ["deadline", "due date", "overdue"]):
        return (
            "A deadline is the date by which you plan to complete the goal.\n\n"
            "On the main page you can see:\n"
            "- How many days are left until the deadline\n"
            "- 'Deadline passed' – if the date has already passed\n\n"
            "Tip: set realistic deadlines and update progress regularly!"
        )

    if any(w in msg for w in ["statistics", "stats", "how many", "my goals"]):
        total = len(goals)
        completed_count = sum(1 for g in goals if g.is_completed())
        active = total - completed_count
        avg_progress = int(sum(g.progress for g in goals) / total) if total > 0 else 0

        from collections import defaultdict
        category_counts = defaultdict(int)
        for goal in goals:
            if goal.is_completed():
                category_counts[goal.goal_class] += 1
        category_info = ""
        if category_counts:
            category_info = "\n\nBy category:\n"
            for cat, count in category_counts.items():
                category_info += f"{cat.capitalize()}: {count}\n"

        return (
            f"Your statistics:\n\n"
            f"Total goals: {total}\n"
            f"Completed: {completed_count}\n"
            f"Active: {active}\n"
            f"Average progress: {avg_progress}%"
            + category_info
            + ("\n\nGreat work! Keep it up!" if completed_count > 0 else "\n\nAdd your first goal and start your journey to success!")
        )

    if any(w in msg for w in ["motivation", "motivate", "inspire", "tired", "don't want", "lazy", "hard"]):
        return random.choice(MOTIVATIONAL_QUOTES)

    if any(w in msg for w in ["tip", "advice", "hint", "recommendation"]):
        return "Tip:\n\n" + random.choice(TIPS)

    if any(w in msg for w in ["thank", "thanks", "thx", "appreciate"]):
        return "You're welcome! If you have more questions – I'm always ready to help!"

 
    if any(w in msg for w in ["bye", "goodbye", "see you", "exit"]):
        return "Goodbye! Good luck with your goals!"


    if any(w in msg for w in ["completed", "finished", "list of completed"]):
        return "The 'Completed' section is in the navigation bar at the top. It stores all goals you've reached 100% on."


    if any(w in msg for w in ["what is this", "about", "tracker", "purpose"]):
        return (
            "This is a goal tracker – an application for managing your tasks and goals!\n\n"
            "Main features:\n"
            "- Add goals with deadlines and categories\n"
            "- Track progress in percent\n"
            "- Add notes to each goal\n"
            "- Earn achievements by category\n"
            "- Keep a history of completed goals"
        )

    return (
        "I didn't quite understand your question.\n\n"
        "Try asking about:\n"
        "- Adding or deleting a goal\n"
        "- Updating progress\n"
        "- Notes and deadlines\n"
        "- Achievements (now by category!)\n"
        "- Motivation and tips\n\n"
        "Or click one of the quick reply buttons above!"
    )

CLASSES = ["household", "work", "personal"]

ACHIEVEMENTS = {
    "household": {
        3: "Homemaker",
        5: "A place for everything",
        10: "No dust exists"
    },
    "work": {
        3: "It's been a hard day's night",
        5: "Working like a dog",
        10: "Sleeping like a log"
    },
    "personal": {
        3: "You're already better! For real!",
        5: "Keep going like that!",
        10: "Here it is, willpower!"
    }
}

def days_left(deadline):
    try:
        deadline_date = datetime.strptime(deadline, "%Y-%m-%d")
        return (deadline_date - datetime.today()).days
    except:
        return 0

def count_completed_by_class(goals):
    counts = {c: 0 for c in CLASSES}
    for goal in goals:
        if goal.is_completed() and goal.goal_class in counts:
            counts[goal.goal_class] += 1
    return counts

def check_new_achievement(goals):
    counts = count_completed_by_class(goals)
    shown = get_shown_achievements()
    for goal_class, milestones in ACHIEVEMENTS.items():
        completed_in_class = counts.get(goal_class, 0)
        for number, text in milestones.items():
            achievement_id = f"{goal_class}_{number}"
            if completed_in_class >= number and achievement_id not in shown:
                add_shown_achievement(achievement_id)
                return f"New achievement ({goal_class.capitalize()}): {text}"
    return None

@app.route("/")
def index():
    goals = get_all_goals()
    unfinished = []
    for goal in goals:
        if not goal.is_completed():
            unfinished.append({
                "id": goal.id,
                "goal": goal,
                "days_left": days_left(goal.deadline)
            })
    achievement = request.args.get("achievement")
    return render_template("index.html", goals=unfinished, achievement=achievement)

@app.route("/completed")
def completed():
    goals = get_all_goals()
    completed_goals = []
    for goal in goals:
        if goal.is_completed():
            completed_goals.append({"id": goal.id, "goal": goal})
    return render_template("completed.html", goals=completed_goals)

@app.route("/add_page")
def add_page():
    return render_template("add.html", classes=CLASSES)

@app.route("/achievements")
def achievements():
    goals = get_all_goals()
    counts = count_completed_by_class(goals)
    return render_template("achievements.html", counts=counts, achievements_dict=ACHIEVEMENTS)

@app.route("/add", methods=["POST"])
def add_goal_route():
    name = request.form["name"]
    deadline = request.form["deadline"]
    goal_class = request.form["class"].lower()
    goal = Goal(name, deadline, goal_class)
    add_goal(goal)
    return redirect("/")

@app.route("/update/<int:goal_id>", methods=["POST"])
def update_goal(goal_id):
    progress = int(request.form["progress"])
    if progress < 0: progress = 0
    if progress > 100: progress = 100
    update_goal_progress(goal_id, progress)
    goals = get_all_goals()
    achievement = check_new_achievement(goals)
    if achievement:
        return redirect(url_for("index", achievement=achievement))
    return redirect("/")

@app.route("/note/<int:goal_id>", methods=["POST"])
def add_note(goal_id):
    text = request.form["note"]
    goal = get_goal_by_id(goal_id)
    if goal:
        note = Note(text, goal.progress, datetime.today().strftime("%Y-%m-%d %H:%M"))
        add_note_to_goal(goal_id, note)
    return redirect("/")

@app.route("/complete/<int:goal_id>")
def complete_goal(goal_id):
    update_goal_progress(goal_id, 100)
    goals = get_all_goals()
    achievement = check_new_achievement(goals)
    if achievement:
        return redirect(url_for("index", achievement=achievement))
    return redirect("/")

@app.route("/delete/<int:goal_id>")
def delete_goal(goal_id):
    database.delete_goal(goal_id)  
    return redirect("/")

@app.route("/chat")
def chat_page():
    return render_template("chat.html")

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    if not data or "message" not in data:
        return jsonify({"reply": "Empty message. Please try again."})
    message = data["message"]
    save_chat_message("user", message)
    goals = get_all_goals()
    reply = get_bot_reply(message, goals)
    save_chat_message("bot", reply)
    return jsonify({"reply": reply})

@app.route("/chat_history")
def chat_history():
    history = get_chat_history(100)
    return render_template("chat_history.html", history=history)

if __name__ == "__main__":
    app.run(debug=True)