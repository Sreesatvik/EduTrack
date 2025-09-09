from psutil import users
import streamlit as st
import json

def save_users_to_json(users):
    """Saves user data to a JSON file."""
    with open('users.json', 'w') as f:
        json.dump(users, f, indent=4)

def load_users_from_json():
    """Loads user data from a JSON file, or creates one if it doesn't exist."""
    try:
        with open('users.json', 'r') as f:
            data = json.load(f)

            # Ensure all required keys exist for each user
            for username, user_data in data.items():
                role = user_data.get("role")

                if role == "student":
                    user_data.setdefault("study_resources", [])
                    user_data.setdefault("quizzes", [])
                    user_data.setdefault("submissions", [])

                elif role == "teacher":
                    user_data.setdefault("study_resources", [])
                    user_data.setdefault("quizzes", [])
                    user_data.setdefault("submissions", [])

            return data

    except (FileNotFoundError, json.JSONDecodeError):
        # Create a default user file if none exists
        initial_users = {
            "teacher": {
                "password": "password123",
                "role": "teacher",
                "study_resources": [],
                "quizzes": [],
                "submissions": []
            },
            "student": {
                "password": "password123",
                "role": "student",
                "study_resources": [],
                "quizzes": [],
                "submissions": []
            }
        }
        save_users_to_json(initial_users)
        return initial_users


def show_teacher_dashboard_1(users):
    """Displays the teacher-specific dashboard."""
    st.header("Teacher Dashboard")
    st.write("This is a restricted area for teachers.")
    
    # --- Teacher Dashboard Features ---
    tab1, tab2, tab3 = st.tabs(["Upload Resources", "Create Quiz", "View Submissions"])
    
    with tab1:
        st.subheader("Upload Study Resources")
        with st.form("resource_form"):
            resource_title = st.text_input("Resource Title")
            resource_type = st.selectbox("Resource Type", ["Link", "Text Notes", "PDF (Not supported in this version)"])
            resource_content = st.text_area("Content (Link URL or text notes)")
            
            submitted = st.form_submit_button("Add Resource")
            
            if submitted and resource_title and resource_content:
                # Add the resource to the user's data
                users[st.session_state.username]['study_resources'].append({
                    'title': resource_title,
                    'type': resource_type,
                    'content': resource_content
                })
                save_users_to_json(users)
                st.success("Resource added successfully!")
        
        st.subheader("Existing Resources")
        resources = users[st.session_state.username]['study_resources']
        if resources:
            for res in resources:
                st.markdown(f"**{res['title']}** ({res['type']})")
                if res['type'] == 'Link':
                    st.markdown(f"[{res['content']}]({res['content']})")
                else:
                    st.write(res['content'])
                st.markdown("---")
        else:
            st.info("No study resources uploaded yet.")
    
    with tab2:
        st.subheader("Create a Simple Quiz/Assignment")
        with st.form("quiz_form"):
            quiz_title = st.text_input("Quiz Title")
            question_text = st.text_input("Question")
            # Simplified to a single-question, short-answer quiz
            correct_answer = st.text_input("Correct Answer")
            
            submitted = st.form_submit_button("Create Quiz")
            
            if submitted and quiz_title and question_text and correct_answer:
                users[st.session_state.username]['quizzes'].append({
                    'title': quiz_title,
                    'question': question_text,
                    'answer': correct_answer,
                    'quiz_id': f"{quiz_title}-{st.session_state.username}",
                    'teacher_username': st.session_state.username
                })
                save_users_to_json(users)
                st.success("Quiz created successfully!")
        
        st.subheader("Your Quizzes")
        quizzes = users[st.session_state.username]['quizzes']
        if quizzes:
            for quiz in quizzes:
                st.markdown(f"**{quiz['title']}**")
                st.write(f"Question: {quiz['question']}")
                st.info(f"Answer: {quiz['answer']}")
                st.markdown("---")
        else:
            st.info("No quizzes created yet.")
    
    with tab3:
        st.subheader("View Student Submissions")
        submissions = users[st.session_state.username].get("submissions", [])
        if submissions:
            for sub in submissions:
                st.markdown(f"**Student: {sub['student_username']}**")
                st.write(f"Assignment: {sub['assignment_title']}")
                st.write(f"Submission: {sub['submission_content']}")
                st.markdown("---")
        else:
            st.info("No student submissions to display yet.")


def show_student_dashboard(users):
    """Displays the student-specific dashboard safely with unique form keys."""
    st.header("Student Portal")
    st.success("Access your assignments, quizzes, and progress here.")

    tab1, tab2, tab3 = st.tabs(["Study Resources", "Quizzes", "Progress"])

    # ---------------- Study Resources ----------------
    with tab1:
        st.subheader("Study Resources")
        all_resources = [
            res for u in users.values() if u.get("role") == "teacher"
            for res in u.get("study_resources", [])
        ]
        if all_resources:
            for res in all_resources:
                st.markdown(f"**{res['title']}** ({res['type']})")
                if res["type"] == "Link":
                    st.markdown(f"[{res['content']}]({res['content']})")
                else:
                    st.write(res["content"])
                st.markdown("---")
        else:
            st.info("No study resources available yet.")

    # ---------------- Quizzes & Assignments ----------------
    with tab2:
        st.subheader("Quizzes and Assignments")
        all_quizzes = [
            q for u in users.values() if u.get("role") == "teacher"
            for q in u.get("quizzes", [])
        ]

        if all_quizzes:
            for i, quiz in enumerate(all_quizzes):
                # Generate a **globally unique key** for each form
                form_key = f"quiz_form_{quiz['quiz_id']}_{i}"
                input_key = f"answer_{quiz['quiz_id']}_{i}"

                with st.form(form_key, clear_on_submit=True):
                    st.markdown(f"**Quiz: {quiz['title']}**")
                    st.write(f"Question: {quiz['question']}")
                    student_answer = st.text_input("Your Answer", key=input_key)
                    submitted = st.form_submit_button("Submit")

                    if submitted:
                        is_correct = student_answer.strip().lower() == quiz['answer'].strip().lower()

                        # Save submission to student record
                        student_submissions = users[st.session_state.username].setdefault('submissions', [])
                        student_submissions.append({
                            'quiz_title': quiz['title'],
                            'student_answer': student_answer,
                            'correct_answer': quiz['answer'],
                            'is_correct': is_correct
                        })

                        # Save submission to teacher record
                        teacher_username = quiz.get('teacher_username')
                        if teacher_username and teacher_username in users:
                            teacher_submissions = users[teacher_username].setdefault('submissions', [])
                            teacher_submissions.append({
                                'student_username': st.session_state.username,
                                'assignment_title': quiz['title'],
                                'submission_content': student_answer
                            })

                        save_users_to_json(users)

                        if is_correct:
                            st.success("Correct answer submitted!")
                        else:
                            st.error(f"Incorrect. The correct answer was: {quiz['answer']}")
                        
                        st.session_state["rerun_flag"] = not st.session_state.get("rerun_flag", False)
                st.markdown("---")
        else:
            st.info("No quizzes available yet.")

    # ---------------- Progress & History ----------------
    with tab3:
        st.subheader("Your Progress")
        submissions = users[st.session_state.username].get('submissions', [])

        if submissions:
            total_count = len(submissions)
            correct_count = sum(1 for sub in submissions if sub['is_correct'])
            st.metric("Quizzes Completed", total_count)
            st.metric("Correct Answers", f"{correct_count}/{total_count}")

            st.markdown("---")
            st.subheader("Submission History")
            for sub in submissions:
                st.markdown(f"**Quiz: {sub['quiz_title']}**")
                st.write(f"Your Answer: {sub['student_answer']}")
                st.write(f"Correct Answer: {sub['correct_answer']}")
                if sub['is_correct']:
                    st.success("Result: Correct")
                else:
                    st.error("Result: Incorrect")
                st.markdown("---")
        else:
            st.info("You have not submitted any quizzes yet.")

# --- Main Application Logic ---

def page():
    """
    Main function to run the Streamlit app.
    Handles the UI and logic for login, signup, and content display.
    """
    # Initialize session state variables
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    if 'username' not in st.session_state:
        st.session_state.username = None
    if 'role' not in st.session_state:
        st.session_state.role = None
    
    # Load users from the JSON file
    users = load_users_from_json()

    # --- UI & Authentication Flow ---
    
    # Check if the user is logged in
    if st.session_state.logged_in:
        # Display content based on user role
        st.title(f"Welcome, {st.session_state.role.capitalize()}!")
        st.write(f"You are logged in as: {st.session_state.username}")
        
        # Display specific content for teachers
        if st.session_state.role == 'teacher':
            show_teacher_dashboard_1(users)
        
        # Display specific content for students
        elif st.session_state.role == 'student':
            show_student_dashboard(users)

        # Logout button
        if st.button("Logout"):
            st.session_state.logged_in = False
            st.session_state.username = None
            st.session_state.role = None
            st.rerun() # Rerun the app to show the login page

    else:
        # User is not logged in, display login/signup options
        st.sidebar.title("Login or Sign Up")
        
        page = st.sidebar.radio("Go to", ["Login", "Sign Up"])
        
        if page == "Login":
            st.header("Login")
            with st.form("login_form"):
                username = st.text_input("Username")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Login")
                if submitted:
                    if username in users and users[username]['password'] == password:
                        st.session_state.logged_in = True
                        st.session_state.username = username
                        st.session_state.role = users[username]['role']
                        st.success("Login successful!")
                        st.rerun()
                    else:
                        st.error("Invalid username or password.")
        
        elif page == "Sign Up":
            st.header("Sign Up")
            with st.form("signup_form"):
                username = st.text_input("Username")
                password = st.text_input("Password", type="password")
                role = st.selectbox("Role", ["student", "teacher"])
                submitted = st.form_submit_button("Sign Up")
                if submitted:
                    if username in users:
                        st.error("Username already exists. Please log in instead.")
                    else:
                        # Initialize new user with empty data lists
                        if role == 'teacher':
                            users[username] = {'password': password, 'role': role, 'study_resources': [], 'quizzes': [], 'submissions': []}
                        else:
                            users[username] = {'password': password, 'role': role, 'submissions': []}
                        save_users_to_json(users) # Save the new user
                        st.session_state.logged_in = True
                        st.session_state.username = username
                        st.session_state.role = role
                        st.success("Sign up successful! You are now logged in.")
                        st.rerun()
if __name__ == "__main__":
    page()
