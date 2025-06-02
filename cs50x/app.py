from flask import Flask, render_template, request, redirect, session, g, url_for
from flask_session import Session
from functools import wraps
from werkzeug.security import check_password_hash, generate_password_hash
import sqlite3
import random
import time

app = Flask(__name__)

# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)


# I have used github copilot to help me with this code.
# CS50x Flask app final project-randomized quiz on user selected topics and customizable notecards?

# Initialize the database connection
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect("study.db")
        g.db.row_factory = sqlite3.Row # This allows us to access columns by name
    return g.db

@app.teardown_appcontext
def close_db(error):
    db = g.pop("db", None)
    if db is not None:
        db.close()

def login_required(f):
    """
    Decorate routes to require login.

    https://flask.palletsprojects.com/en/latest/patterns/viewdecorators/
    """

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect("/login")
        return f(*args, **kwargs)
    return decorated_function

# CS50x Flask app final project-randomized quiz on user selected topics and customizable notecards?
@app.route("/", methods=["GET", "POST"])
@login_required
def index():
    if request.method == "POST" and request.form.get("action") == "/logout":
        return redirect("/logout")
    home = True
    return render_template("index.html", home=home)
@app.route("/get_topics", methods=["GET", "POST"])
@login_required
def get_topics():
    if request.method == "POST":
        # Handle the logic to get topics from the database
        topics = request.form.get("topic")
        description = request.form.get("description")
        #currently we only allow one topic to be entered at a time
        # For now, we will just return the topics as a list
        questions = request.form.getlist("questions")
        answers = request.form.getlist("answers")
        if not topics:
            return render_template("get_topics.html", error="Please enter at least one topic.")
        if not questions:
            return render_template("get_topics.html", error="Please enter at least one question.")
        if len(questions) != len(answers):
            return render_template("get_topics.html", error="Please make sure the number of questions and answers match.")
        db = get_db()
        db.execute("INSERT INTO question_sets (user_id, title, description, count_questions) VALUES (?, ?, ?, ?)", (session["user_id"], topics, description, len(questions)))
        db.commit()
        
        set_id = db.execute("SELECT id FROM question_sets WHERE user_id = ? AND title = ?", (session["user_id"], topics)).fetchone()
        # Insert the questions into the database
        for i in range(len(questions)):
            db = get_db()
            db.execute("INSERT INTO questions (set_id, question_number, question, answer) VALUES (?, ?, ?, ?)", (set_id[0], i, questions[i], answers[i]))
            db.commit()
        return redirect("/")
    # This function should interact with the database to insert the list of topics
    # This function should return a list of topics from the database
    # For now, we will return a static list of topics
    return render_template("get_topics.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        # Handle the registration logic here
        username = request.form.get("username")
        password = request.form.get("password")
        check_password = request.form.get("confirm")
        #add error messages for empty fields
        if not username or not password or not check_password:
            return redirect("/register")
        if password != check_password:
            # If the passwords do not match, redirect to the login page
            return redirect("/register")
        hashed_password = generate_password_hash(password, method='pbkdf2:sha256')
        db = get_db()
        db.execute("INSERT INTO users (username, hashed_password) VALUES (?, ?)", (username, hashed_password))
        db.commit()
        #only need con.commit if modifying the database
        # For now, we will just redirect to the index page
        return redirect("/")
    else:
        # Render the registration template
        return render_template("register.html")
@app.route("/login", methods=["GET", "POST"])
def login():
    session.clear()  # Clear any existing session data
    if request.method == "POST":
        # Handle the login logic here
        username = request.form.get("username")
        password = request.form.get("password")
        
        #add error messages for empty fields
        #add check password and username against the database users with hash
        db = get_db()
        user_info = db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()

        if not user_info or not check_password_hash(
            user_info[2], password
        ):
            # If the username or password is incorrect, redirect to the login page
            return render_template("login.html", error="Invalid username or password")
        session["user_id"] = user_info[0]
        # For now, we will just redirect to the index page
        return redirect("/")
    else:
        # Render the login template
        return render_template("login.html")

@app.route("/flashcards", methods=["GET", "POST"])
@login_required
def flashcards():
    if "topics" in request.args:
        topics=request.args["topics"].split(",")
        db = get_db()
        set = db.execute("SELECT * FROM question_sets WHERE user_id = ? AND title = ?", (session["user_id"], topics[0])).fetchone()
        # set is a tuple/list with the set_id, user_id, title, and count_questions
        questions = db.execute("SELECT * FROM questions WHERE set_id = ?", (set[0],)).fetchall()
        
        # If topics are provided in the query string, redirect to show_flashcards
        return render_template("flashcards.html", set=set, user=session["user_id"], questions=questions)
    if request.method == "POST":
        # Get the selected topics from the form
        user_topics = request.form.getlist("topics")
        if not user_topics:
            return render_template("flashcards_base.html", error="Please select at least one topic.")
        return redirect(url_for("flashcards", topics=','.join(user_topics)))
    db = get_db()
    options = [row[0] for row in db.execute("SELECT title FROM question_sets WHERE user_id = ?", (session["user_id"],)).fetchall()]        # Render the flashcards template with the selected topics
    if not options:
        return render_template("flashcards_base.html", error="No topics available. Please create a topic first.")
    return render_template("flashcards_base.html", topics=options)
    
@app.route("/quiz", methods=["GET", "POST"])
@login_required
def quiz():
    db = get_db()
    if request.method == "POST":
        taken = request.form.get("taken")
        if taken:
            # If the quiz has already been taken, redirect to scores
            #add logic to save the score to the database\
            user_answers = request.form.getlist("answer")
            question_ids = request.form.getlist("question_id")
            set_id = request.form.get("set_id")
            type = request.form.get("type")
            if len(user_answers) != len(question_ids):
                return redirect(url_for("quiz", 
                    error="Mismatch between answers and questions. Please answer all questions."))
            if type not in ["short_answer", "multiple_choice", "true_false"]:
                return render_template("quiz_base.html", error="Invalid quiz type selected.")
            db = get_db()
            questions = db.execute("SELECT * FROM questions WHERE set_id = ?", (request.form.get("set_id"),)).fetchall()
            if not questions:
                return render_template("quiz_base.html", error="Error: Scoring failed. No questions found for the selected set.")
            if type == "short_answer" or type == "multiple_choice":
                num_correct = 0
                for i in range(len(user_answers)):
                    qid = int(question_ids[i])
                    # Find the question with this id
                    question = next(q for q in questions if q["question_number"] == qid)
                    if user_answers[i].strip().lower() == question["answer"].strip().lower():
                        num_correct += 1
            elif type == "true_false":
                num_correct = 0
                correct_answer = request.form.getlist("correct_answer")
                for i in range(len(user_answers)):
                    qid = int(question_ids[i])
                    # If the question is true/false, check the answer
                    if correct_answer[i]:
                        if user_answers[i].strip().lower() == correct_answer[i].strip().lower():
                            num_correct += 1
                    
                    # Find the question with this id
                    question = next(q for q in questions if q["question_number"] == qid)
                    if user_answers[i].strip().lower() == question["answer"].strip().lower():
                        num_correct += 1
            
            db = get_db()
            db.execute(
                "INSERT INTO scores (user_id, set_id, type, num_questions, num_correct, timestamp) VALUES (?, ?, ?, ?, ?, ?)", 
                (session["user_id"], set_id, type, request.form.get("num_questions"), num_correct, int(time.time()))
            )
            db.commit()
            # Redirect to scores page
            return redirect(url_for("scores"))
        # If the quiz has not been taken, process the form data
        topics = request.form.getlist("topics")
        type = request.form.get("type")
        num = request.form.get("num_questions")
        return redirect(url_for("quiz", topics=','.join(topics), type=type, num_questions=num))
    elif "topics" in request.args:
        topics = request.args["topics"].split(",")
        type = request.args.get("type")
        num = request.args.get("num_questions")
        set = db.execute("SELECT * FROM question_sets WHERE user_id = ? AND title = ?", (session["user_id"], topics[0])).fetchone()
        if not set:
            return render_template("quiz_base.html", error="No sets found for the selected topic.")
        questions = db.execute("SELECT * FROM questions WHERE set_id = ?", (set[0],)).fetchall()
        if not set:
            return render_template("quiz_base.html", error="No sets found for the selected topic.")
        if not questions:
            return render_template("quiz_base.html", error="No questions found for the selected topic.")
        if not type:
            return render_template("quiz_base.html", error="Please select a quiz type.")
        random.shuffle(questions)
        if num:
            num = int(num)
            questions = questions[:num]  # Limit the number of questions to num
        if type == "multiple_choice":
            options = []
            for question in questions:
                choices = [question["answer"]]
                other_answers = db.execute(
                    "SELECT answer FROM questions WHERE set_id = ? AND answer != ?",
                    (set[0], question["answer"])
                ).fetchall()
                other_answers = [a["answer"] for a in other_answers]
                random.shuffle(other_answers)
                choices.extend(other_answers[:3])
                random.shuffle(choices)
                options.append(choices)
            return render_template("quiz.html", set=set, options=options, num=num, type=type, user=session["user_id"], questions=questions)
        elif type == "true_false":
            u = []
            for question in questions:
                
                choices = [{
                    'answer': question["answer"],
                    'correct_a': True,
                    }]
                db = get_db()
                other_answers = db.execute(
                    "SELECT answer FROM questions WHERE set_id = ? AND answer != ?",
                    (set[0], question["answer"])
                ).fetchall()
                other_answers = [a["answer"] for a in other_answers]
                random.shuffle(other_answers)
                if other_answers:
                    false = { 
                        'answer': other_answers[0],
                        'correct_a': False,
                        }
                else:
                    false = { 
                        'answer': "No other answers available",
                        'correct_a': False,
                        }
                choices.append(false)
                random.shuffle(choices)
                choice = choices[0]
                tf_options = [ 'True', 'False' ]
                u.append(choice)
            print(u)
            tf_options = [ 'True', 'False' ]
            return render_template("quiz.html", set=set, tf_options=tf_options, options=u, num=num, type=type, user=session["user_id"], questions=questions)
        elif type == "short_answer":
            return render_template("quiz.html", set=set, options=None, num=num, type=type, user=session["user_id"], questions=questions)
    # Default: show quiz selection form
    options = [row[0] for row in db.execute("SELECT title FROM question_sets WHERE user_id = ?", (session["user_id"],)).fetchall()]
    if not options:
        return render_template("quiz_base.html", error="No topics available. Please create a topic first.")
    return render_template("quiz_base.html", topics=options)

@app.route("/logout", methods=["GET", "POST"])
@login_required
def logout():
    """
    Log user out.
    """
    session.clear()
    return redirect("/login")
@app.route("/scores", methods=["GET"])
@login_required
def scores():
    """
    Display the user's scores.
    """
    # Fetch scores from the database
    user_id = session["user_id"]
    db = get_db()
    scores = db.execute("SELECT * FROM scores WHERE user_id = ?", (user_id,)).fetchall() or ["No scores available yet."] 
    person = db.execute("SELECT username FROM users WHERE id = ?", (user_id,)).fetchone()
    if not scores:
        return render_template("scores.html", error="No scores available yet.", person=person)
    
    #change all SQL results to their own lists
    lst = []
    for score in scores:
        date = (time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(score["timestamp"])))
        topic = db.execute("SELECT title FROM question_sets WHERE id = ?", (score["set_id"],)).fetchone()[0]
        percent_correct = (score["num_correct"] / score["num_questions"]) * 100 if score["num_questions"] > 0 else 0
        percent_correct = f"{percent_correct:.2f}%"
        dict = {
            "date": date,
            "topic": topic,
            "num_questions": score["num_questions"],
            "num_correct": score["num_correct"],
            "percent_correct": percent_correct,
            "type": score["type"]
        }
        lst.append(dict)
    return render_template("scores.html", scores=lst, person=person)