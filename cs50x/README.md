# Study All
#### Video Demo:  <URL https://youtu.be/TeEvv2F-BBU>
#### Description: 
CS50x final project-Flask application \
A study tool called Study All

## Features

#### Personal Notes and Study Sets
- Study All allows users to input their own notes, create multiple study sets, and organize them by topic. This gives the user a more personalized and targeted study experience by testing themselves on their own data.

#### Centralized User Dashboard
- After logging in, users are taken to a personalized homepage that provides quick access to all study tools: quizzes, flashcards, and past scores.

#### Dynamic Quizzes
- Users can take quizzes generated from their own question sets. Questions are presented in randomized order to enhance memory retention and reduce predictability. Users can also choose different quiz formats and specify the number of questions they'd like to answer.

#### Customizable Flashcards
- Users can create their own flashcards for any topic they wish to study. These cards can be reviewed in Study All at any time, providing a flexible alternative to static, paper-based studying.

#### User Authentication and Account Management
- The application supports secure user registration, login, and logout functionality. Each user's data: flashcards, quizzes, and scores are saved with their unique account id in SQL.

#### Progress Tracking and Score History
- Study All automatically tracks the results of each quiz attempt, storing scores under the user’s profile in the scores table. This allows users to monitor their performance over time and identify areas that need improvement in "/scores".

## Decisions in design
### Flashcards
I was not sure how to create a virtual flashcard like those in flashcards.html, so I searched around the internet for a bit before I stumbled across accordians on a website called w3schools.com which seemed to work well, once I made some edits to the tutorial version.

### Types of Quizzes
I spent far too much time deciding what types of quizzes my web application would have and how to implement their backend, both for creation and scoring.  My "/quiz" route is the longest in my app.py file, totaling over 120 lines. In the end, I decided to go with multiple choice, short answer, and true or false.  My reasoning behind this decision was that these would be the most common options for a user to face when they have to take the actual test or quiz on the topic.
### Table Organization
I created and deleted my SQL tables constantly, trying to add new columns or parameters.  I did not come in with a clear vision of what I wanted Study All to accomplish, so my original table design reflected this.  Eventually, I refined the database table by table and column by column, but I wish that I had waited to implement it.

## Files
### Static
#### styles.css
- Styles.css is used to make the web application look better and enhances the user's experience by ensuring that pages are visually appealing and consistent.  Also used to create flashcards for flashcards.html.
### Templates
#### layout.html
- Layout.html creates the base template that all the other .html files use as their base and gets both styles.css and Bootstrap.
#### register.html
- Register.html creates an account for each user.
#### login.html and logout.html
- Login.html and logout.html allow for sessions for the user to be able to use the platform.
#### get_topics.html
- Get_topics.html allows the user to add their own specific sets of topics to study with.
#### index.html
- Index.html serves as the user's homepage and provides easy access to the other features of the web application.
#### flashcards_base.html and quiz_base.html
- Flashcards_base.html and quiz_base.html allow the user to choose their topic that they are studying.
- In the case of quiz_base.html, the page also allows for different types of quizzes and a variable number of questions.
#### flashcards.html
- Flashcards.html displays the flashcards from the set that the user requested in flashcards_base.html.
#### quiz.html
- Quiz.html displays the user's personalized quiz from arguments in the url.
#### scores.html
- Scores.html displays a table of all of the user's scores on previous quizzes.
### app.py
App.py is a python file that has routes to html, redirects with keys in urls, and logic to store data in SQL.  Different functions are used for different interactions that a user can have with Study All.  Python is used in routes to return variables alongside the render_template function.  Redirects are used after a user has submitted a form or finished with the route.  App.py also uses python to call SQL and execute a query in study.db.
### SQL.txt and study.db
Text file used to store create table statements.\
The study.db file (created by executing the SQL commands in SQL.txt) stores all saved data for the application.
