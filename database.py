import sqlite3
import time

# Connect to our database
def connect_db():
    connection = sqlite3.connect("christmas_quiz.db")
    return connection

# Create our participants table
def create_tables():

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS participants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT NOT NULL UNIQUE
        )
    """)

    connection.commit()
    connection.close()

# Save a participant
def add_participant(name, phone):

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO participants (name, phone)
        VALUES (?, ?)
    """, (name, phone))

    connection.commit()
    connection.close()

# Retrieve all participants
def get_participants():

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM participants")

    participants = cursor.fetchall()

    connection.close()

    return participants

def create_questions_table():

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL,
            correct_answer TEXT NOT NULL,
            difficulty TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()

# Add a new question
def add_question(question, correct_answer, difficulty):

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO questions (question, correct_answer, difficulty)
        VALUES (?, ?, ?)
    """, (question, correct_answer, difficulty))

    connection.commit()
    connection.close()

    # Retrieve all questions
def get_questions():

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM questions")

    questions = cursor.fetchall()

    connection.close()

    return questions

    # Retrieve questions by difficulty
def get_questions_by_difficulty(difficulty):

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM questions
        WHERE difficulty = ?
    """, (difficulty,))

    questions = cursor.fetchall()

    connection.close()

    return questions

# Create the entries table
def create_entries_table():

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            participant_id INTEGER NOT NULL,
            difficulty TEXT NOT NULL,
            stake INTEGER NOT NULL,
            question_id INTEGER,
            payment_status TEXT DEFAULT 'Pending',
            answer TEXT,
            result TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (participant_id)
                REFERENCES participants(id),

            FOREIGN KEY (question_id)
                REFERENCES questions(id)
        )
    """)

    connection.commit()
    connection.close()

def create_entry(participant_id, difficulty, stake):

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO entries (
            participant_id,
            difficulty,
            stake
        )
        VALUES (?, ?, ?)
    """, (participant_id, difficulty, stake))

    connection.commit()

    entry_id = cursor.lastrowid

    connection.close()

    return entry_id

# Update payment status
def update_payment_status(entry_id, status):

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE entries
        SET payment_status = ?
        WHERE id = ?
    """, (status, entry_id))

    connection.commit()
    connection.close()

# Assign a question to a game entry
def assign_question(entry_id, question_id):

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE entries
        SET question_id = ?
        WHERE id = ?
        AND payment_status = 'Verified'
        AND question_id IS NULL
    """, (question_id, entry_id))

    connection.commit()

    assigned = cursor.rowcount == 1

    connection.close()

    return assigned

# Assign a question to a game entry
def assign_question(entry_id, question_id):

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE entries
        SET question_id = ?
        WHERE id = ?
        AND payment_status = 'Verified'
        AND question_id IS NULL
        AND EXISTS (
            SELECT 1
            FROM questions
            WHERE questions.id = ?
            AND questions.difficulty = entries.difficulty
        )
    """, (question_id, entry_id, question_id))

    connection.commit()

    assigned = cursor.rowcount == 1

    connection.close()

    return assigned

# Add timer column if it does not exist
def add_timer_column():

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("PRAGMA table_info(entries)")
    columns = [column[1] for column in cursor.fetchall()]

    if "started_at" not in columns:
        cursor.execute("""
            ALTER TABLE entries
            ADD COLUMN started_at REAL
        """)

    connection.commit()
    connection.close()

    # Start the answer timer
#def start_timer(entry_id):
#
#    connection = connect_db()
#    cursor = connection.cursor()
#
#    cursor.execute("""
#        SELECT difficulty, payment_status, question_id, started_at
#        FROM entries
#        WHERE id = ?
#    """, (entry_id,))
#
#    entry = cursor.fetchone()
#
#    if entry is None:
#        connection.close()
#        return False
#
#    difficulty, payment_status, question_id, started_at = entry
#
#    if payment_status != "Verified" or question_id is None or started_at is not None:
#        connection.close()
#        return False
#
#    cursor.execute("""
#        UPDATE entries
#        SET started_at = ?
#        WHERE id = ?
#    """, (time.time(), entry_id))
#
 #   connection.commit()
#   connection.close()
#
#    return True"""


# Start the answer timer
def start_timer(entry_id):

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT difficulty, payment_status, personal_question, started_at
        FROM entries
        WHERE id = ?
    """, (entry_id,))

    entry = cursor.fetchone()

    if entry is None:
        connection.close()
        return False

    difficulty, payment_status, question, started_at = entry

    if payment_status != "Verified" or not question or started_at is not None:
        connection.close()
        return False

    cursor.execute("""
        UPDATE entries
        SET started_at = ?
        WHERE id = ?
        AND started_at IS NULL
    """, (time.time(), entry_id))

    connection.commit()
    success = cursor.rowcount == 1
    connection.close()

    return success


# Calculate remaining answer time
#def get_remaining_time(entry_id):
#
#    connection = connect_db()
#    cursor = connection.cursor()
#
#    cursor.execute("""
#        SELECT difficulty, started_at
#        FROM entries
#        WHERE id = ?
#    """, (entry_id,))
#
#    entry = cursor.fetchone()
#    connection.close()
#
#    if entry is None or entry[1] is None:
#        return None
#
#    difficulty, started_at = entry
#
#   duration = 15 if difficulty == "Easy" else 10
#
#    remaining = duration - (time.time() - started_at)
#
#    return max(0, int(remaining))



# Calculate remaining answer time
def get_remaining_time(entry_id):

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT difficulty, started_at
        FROM entries
        WHERE id = ?
    """, (entry_id,))

    entry = cursor.fetchone()
    connection.close()

    if entry is None or entry[1] is None:
        return None

    difficulty, started_at = entry

    if difficulty == "Easy":
        duration = 10
    else:
        duration = 15

    remaining = duration - (time.time() - started_at)

    return max(0, int(remaining + 0.999999))


# Submit and check a participant's answer
#def submit_answer(entry_id, user_answer):
#
#    connection = connect_db()
#    cursor = connection.cursor()
#
#    cursor.execute("""
#        SELECT
#            entries.difficulty,
#            entries.started_at,
#            entries.payment_status,
#            entries.answer,
#            questions.correct_answer
#        FROM entries
 #       JOIN questions
 #       ON entries.question_id = questions.id
#        WHERE entries.id = ?
#    """, (entry_id,))
#
#   entry = cursor.fetchone()
#
#    if entry is None:
#        connection.close()
#        return "Invalid entry"
#
#    difficulty, started_at, payment_status, old_answer, correct_answer = entry
#
#    if payment_status != "Verified" or started_at is None:
#        connection.close()
#        return "Entry is not ready"
#
#    if old_answer is not None:
#        connection.close()
#        return "Answer already submitted"
#
 #   duration = 10 if difficulty == "Easy" else 15
#
#    if time.time() - started_at >= duration:
#
#        cursor.execute("""
#            UPDATE entries
#            SET result = 'Timed Out'
#            WHERE id = ? AND answer IS NULL
#        """, (entry_id,))
#
#        connection.commit()
#        connection.close()
#
#        return "Time expired"
#
#    if user_answer.strip().casefold() == correct_answer.strip().casefold():
#        result = "Won"
#    else:
#        result = "Lost"
#
#    cursor.execute("""
#        UPDATE entries
#        SET answer = ?, result = ?
#        WHERE id = ? AND answer IS NULL
#    """, (user_answer, result, entry_id))
#
 #   connection.commit()
#
#    if cursor.rowcount == 0:
#        connection.close()
#        return "Answer already submitted"
#
#    connection.close()
#
#    return result



# Submit and check a participant's personal answer
#def submit_answer(entry_id, user_answer):
#
#    connection = connect_db()
#   cursor = connection.cursor()
#
#    cursor.execute("""
#        SELECT
#            difficulty,
#            started_at,
#            payment_status,
#            answer,
#            personal_answer
#        FROM entries
#        WHERE id = ?
#   """, (entry_id,))
#
#    entry = cursor.fetchone()
#
#    if entry is None:
#        connection.close()
#        return "Invalid entry"
#
#    difficulty, started_at, payment_status, old_answer, correct_answer = entry
#
#    if payment_status != "Verified" or started_at is None or correct_answer is None:
#        connection.close()
#        return "Entry is not ready"
#
#    if old_answer is not None:
#        connection.close()
#        return "Answer already submitted"
#
#    duration = 10 if difficulty == "Easy" else 15
#
#    if time.time() - started_at >= duration:
#
#        cursor.execute("""
#            UPDATE entries
#            SET result = 'Timed Out'
#            WHERE id = ? AND answer IS NULL
#        """, (entry_id,))
#
#        connection.commit()
#        connection.close()
#
#        return "Time expired"
#
#    if user_answer.strip().casefold() == correct_answer.strip().casefold():
#        result = "Won"
#    else:
#        result = "Lost"
#
#    cursor.execute("""
#        UPDATE entries
#        SET answer = ?, result = ?
#        WHERE id = ? AND answer IS NULL
#    """, (user_answer.strip(), result, entry_id))
#
#    connection.commit()
#
#    if cursor.rowcount == 0:
#        connection.close()
#        return "Answer already submitted"
#
#    connection.close()
#
#    return result


# Submit and check a participant's personal answer
def submit_answer(entry_id, user_answer):

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            difficulty,
            stake,
            started_at,
            payment_status,
            answer,
            personal_answer
        FROM entries
        WHERE id = ?
    """, (entry_id,))

    entry = cursor.fetchone()

    if entry is None:
        connection.close()
        return "Invalid entry"

    difficulty, stake, started_at, payment_status, old_answer, correct_answer = entry

    if payment_status != "Verified" or started_at is None or correct_answer is None:
        connection.close()
        return "Entry is not ready"

    if old_answer is not None:
        connection.close()
        return "Answer already submitted"

    duration = 10 if difficulty == "Easy" else 15

    if time.time() - started_at >= duration:

        cursor.execute("""
            UPDATE entries
            SET result = 'Timed Out'
            WHERE id = ? AND answer IS NULL
        """, (entry_id,))

        connection.commit()
        connection.close()

        return "Time expired"

    if user_answer.strip().casefold() == correct_answer.strip().casefold():
        result = "Won"
    else:
        result = "Lost"

    cursor.execute("""
        UPDATE entries
        SET answer = ?, result = ?
        WHERE id = ? AND answer IS NULL
    """, (user_answer.strip(), result, entry_id))

    if cursor.rowcount == 0:
        connection.close()
        return "Answer already submitted"

    # Automatically create a pending payout for winners
    if result == "Won":

        multiplier = 1.5 if difficulty == "Easy" else 2

        payout_amount = int(stake * multiplier)

        cursor.execute("""
            INSERT OR IGNORE INTO payouts (entry_id, amount)
            VALUES (?, ?)
        """, (entry_id, payout_amount))

    connection.commit()
    connection.close()

    return result



 #Get the question assigned to a participant
def get_assigned_question(entry_id):

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT questions.question, entries.difficulty
        FROM entries
        JOIN questions
        ON entries.question_id = questions.id
        WHERE entries.id = ?
        AND entries.payment_status = 'Verified'
    """, (entry_id,))

    question = cursor.fetchone()

    connection.close()

    return question

# Create payments table
def create_payments_table():

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            entry_id INTEGER NOT NULL UNIQUE,
            network TEXT NOT NULL DEFAULT 'MTN',
            transaction_reference TEXT NOT NULL UNIQUE,
            status TEXT NOT NULL DEFAULT 'Pending',
            submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (entry_id) REFERENCES entries(id)
        )
    """)

    connection.commit()
    connection.close()

# Save payment reference
def add_payment(entry_id, transaction_reference):

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO payments (
            entry_id,
            transaction_reference
        )
        VALUES (?, ?)
    """, (entry_id, transaction_reference))

    connection.commit()
    payment_id = cursor.lastrowid

    connection.close()

    return payment_id

# Administrator verifies or rejects a payment
def verify_payment(payment_id, status):

    if status not in ("Verified", "Rejected"):
        return False

    connection = connect_db()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT entry_id, status
            FROM payments
            WHERE id = ?
        """, (payment_id,))

        payment = cursor.fetchone()

        if payment is None or payment[1] != "Pending":
            return False

        entry_id = payment[0]

        cursor.execute("""
            UPDATE payments
            SET status = ?
            WHERE id = ?
        """, (status, payment_id))

        cursor.execute("""
            UPDATE entries
            SET payment_status = ?
            WHERE id = ?
        """, (status, entry_id))

        connection.commit()

        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# Get all pending payments
def get_pending_payments():

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            payments.id,
            participants.name,
            participants.phone,
            entries.difficulty,
            entries.stake,
            payments.transaction_reference,
            payments.submitted_at
        FROM payments
        JOIN entries
            ON payments.entry_id = entries.id
        JOIN participants
            ON entries.participant_id = participants.id
        WHERE payments.status = 'Pending'
    """)

    payments = cursor.fetchall()

    connection.close()

    return payments


# Get questions belonging to a difficulty
def get_questions_by_difficulty(difficulty):

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, question
        FROM questions
        WHERE difficulty = ?
    """, (difficulty,))

    questions = cursor.fetchall()

    connection.close()
    return questions

# Assign a question to a paid entry
def assign_question(entry_id, question_id):

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT difficulty, payment_status, question_id
        FROM entries
        WHERE id = ?
    """, (entry_id,))

    entry = cursor.fetchone()

    if entry is None:
        connection.close()
        return False

    difficulty, payment_status, current_question = entry

    if payment_status != "Verified" or current_question is not None:
        connection.close()
        return False

    cursor.execute("""
        SELECT id
        FROM questions
        WHERE id = ? AND difficulty = ?
    """, (question_id, difficulty))

    question = cursor.fetchone()

    if question is None:
        connection.close()
        return False

    cursor.execute("""
        UPDATE entries
        SET question_id = ?
        WHERE id = ?
    """, (question_id, entry_id))

    connection.commit()
    connection.close()

    return True

def get_entries_waiting_for_question():
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            entries.id,
            participants.name,
            participants.phone,
            entries.difficulty,
            entries.stake
        FROM entries
        JOIN participants
            ON entries.participant_id = participants.id
        WHERE entries.payment_status = 'Verified'
        AND entries.personal_question IS NULL
    """)

    waiting_entries = cursor.fetchall()
    connection.close()

    return waiting_entries



def get_or_create_participant(name, phone):
    connection = connect_db()
    cursor = connection.cursor()

    # Check whether this phone number already exists
    cursor.execute(
        "SELECT id FROM participants WHERE phone = ?",
        (phone,)
    )

    participant = cursor.fetchone()

    if participant:
        participant_id = participant[0]
    else:
        cursor.execute(
            """
            INSERT INTO participants (name, phone)
            VALUES (?, ?)
            """,
            (name, phone)
        )

        participant_id = cursor.lastrowid
        connection.commit()

    connection.close()

    return participant_id

def assign_personal_question(entry_id, question, correct_answer):
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT payment_status, personal_question
        FROM entries
        WHERE id = ?
    """, (entry_id,))

    entry = cursor.fetchone()

    if not entry:
        connection.close()
        return False, "Entry not found."

    payment_status, existing_question = entry

    if payment_status != "Verified":
        connection.close()
        return False, "Payment has not been verified."

    if existing_question is not None:
        connection.close()
        return False, "A question has already been assigned."

    if not question.strip() or not correct_answer.strip():
        connection.close()
        return False, "Question and answer are required."

    cursor.execute("""
        UPDATE entries
        SET personal_question = ?,
            personal_answer = ?
        WHERE id = ?
        AND personal_question IS NULL
    """, (question.strip(), correct_answer.strip(), entry_id))

    if cursor.rowcount == 1:
        connection.commit()
        connection.close()
        return True, "Personal question assigned successfully."

    connection.close()
    return False, "Could not assign the question."



def add_personal_question_columns():
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("PRAGMA table_info(entries)")
    columns = [column[1] for column in cursor.fetchall()]

    if "personal_question" not in columns:
        cursor.execute("""
            ALTER TABLE entries
            ADD COLUMN personal_question TEXT
        """)

    if "personal_answer" not in columns:
        cursor.execute("""
            ALTER TABLE entries
            ADD COLUMN personal_answer TEXT
        """)

    connection.commit()
    connection.close()


def get_personal_question(entry_id):
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT personal_question, difficulty, payment_status
        FROM entries
        WHERE id = ?
    """, (entry_id,))

    result = cursor.fetchone()
    connection.close()

    if not result:
        return None

    question, difficulty, payment_status = result

    if payment_status != "Verified" or not question:
        return None

    return question, difficulty



# Get the current status of a participant's entry
#def get_entry_status(entry_id):
#
#    connection = connect_db()
#    cursor = connection.cursor()
#
#    cursor.execute("""
#       SELECT payment_status, personal_question, answer, result
#        FROM entries
#        WHERE id = ?
#    """, (entry_id,))
#
#    entry = cursor.fetchone()
#    connection.close()
#
#    if entry is None:
#        return None
#
#    return entry


# Get the current status of a participant's entry
def get_entry_status(entry_id):

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            payment_status,
            personal_question,
            answer,
            result,
            difficulty,
            stake
        FROM entries
        WHERE id = ?
    """, (entry_id,))

    entry = cursor.fetchone()
    connection.close()

    return entry



# Create the payouts table
def create_payouts_table():

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS payouts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            entry_id INTEGER NOT NULL UNIQUE,
            amount INTEGER NOT NULL,
            status TEXT DEFAULT 'Pending',
            transaction_reference TEXT,
            paid_at TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (entry_id) REFERENCES entries(id)
        )
    """)

    connection.commit()
    connection.close()

# Create a payout record after a participant wins
def create_payout(entry_id, amount):

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT OR IGNORE INTO payouts (entry_id, amount)
        VALUES (?, ?)
    """, (entry_id, amount))

    connection.commit()
    connection.close()


# Retrieve all payouts
def get_all_payouts():

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            payouts.id,
            participants.name,
            participants.phone,
            payouts.amount,
            payouts.status,
            payouts.transaction_reference,
            payouts.entry_id
        FROM payouts
        JOIN entries ON payouts.entry_id = entries.id
        JOIN participants ON entries.participant_id = participants.id
        ORDER BY payouts.created_at DESC
    """)

    payouts = cursor.fetchall()

    connection.close()

    return payouts

# Mark a payout as paid
def mark_payout_paid(payout_id, transaction_reference):

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE payouts
        SET
            status = 'Paid',
            transaction_reference = ?,
            paid_at = CURRENT_TIMESTAMP
        WHERE id = ?
        AND status = 'Pending'
    """, (transaction_reference, payout_id))

    connection.commit()

    updated = cursor.rowcount

    connection.close()

    return updated == 1



