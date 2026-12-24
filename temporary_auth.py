import base64

api_user_id = "a7c4e2f1-9b63-4d80-8a25-6f1c3e9b742d"
api_key = input("Paste your new API Key: ")

credentials = f"{api_user_id}:{api_key}"
encoded = base64.b64encode(credentials.encode()).decode()

print("\nYour Authorization value is:")
print("Basic " + encoded)


import streamlit as st

from database import (
    get_or_create_participant,
    create_entry,
    add_payment,
    start_timer,
    get_remaining_time,
    submit_answer,
    get_entry_status,
    add_timer_column,
    get_pending_payments,
    verify_payment,
    get_entries_waiting_for_question,
    assign_personal_question,
    add_personal_question_columns,
    create_payouts_table,
    get_all_payouts,
    mark_payout_paid,
    create_tables,
    create_questions_table,
    create_entries_table,
    create_payments_table,
    add_participant_login_token_column,
    get_or_create_participant_login_token,
    get_participant_by_login_token,
    get_entry_for_participant,
    get_payment_for_entry,
)


# PAGE CONFIGURATION
st.set_page_config(
    page_title="Christmas Quiz",
    page_icon="🎄",
    layout="centered"
)

# Hide Streamlit default footer and branding
st.markdown("""
<style>
footer {
    visibility: hidden;
}

#MainMenu {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)


# DATABASE INITIALIZATION
create_tables()
create_questions_table()
create_entries_table()
create_payments_table()

# Apply database updates
add_timer_column()
add_personal_question_columns()
create_payouts_table()
add_participant_login_token_column()


# MAIN NAVIGATION
st.title("🎄 Christmas Quiz")

section = st.sidebar.radio(
    "Choose Section",
    ["Participant", "Administrator"]
)


# ==========================================
# PARTICIPANT SECTION
# ==========================================

if section == "Participant":

    # RESTORE PARTICIPANT FROM THEIR PRIVATE LINK
    if "participant_id" not in st.session_state:

        saved_token = st.query_params.get("player")

        if saved_token:
            saved_participant = get_participant_by_login_token(saved_token)

            if saved_participant:
                st.session_state["participant_id"] = saved_participant[0]
                st.session_state["participant_name"] = saved_participant[1]

    # RESTORE THE PARTICIPANT'S CURRENT ENTRY
    if "participant_id" in st.session_state and "entry_id" not in st.session_state:

        saved_entry_id = st.query_params.get("entry")

        if saved_entry_id:
            try:
                saved_entry_id = int(saved_entry_id)
                valid_entry_id = get_entry_for_participant(
                    saved_entry_id,
                    st.session_state["participant_id"]
                )

                if valid_entry_id:
                    st.session_state["entry_id"] = valid_entry_id

                    saved_payment_id = get_payment_for_entry(valid_entry_id)

                    if saved_payment_id:
                        st.session_state["payment_id"] = saved_payment_id

                else:
                    st.query_params.pop("entry", None)

            except (TypeError, ValueError):
                st.query_params.pop("entry", None)

    st.subheader("Welcome! Are you ready for the challenge?")

    # SHOW REGISTRATION ONLY TO NEW PARTICIPANTS
    if "participant_id" not in st.session_state:

        st.write("Register below to participate in the Christmas Quiz.")

        with st.form("registration_form"):

            name = st.text_input("Your full name")

            phone = st.text_input(
                "Your phone number",
                placeholder="e.g. 677123456"
            )

            submitted = st.form_submit_button("Continue")

            if submitted:

                if not name.strip() or not phone.strip():

                    st.error("Please enter your name and phone number.")

                else:

                    participant_id = get_or_create_participant(
                        name.strip(),
                        phone.strip()
                    )

                    login_token = get_or_create_participant_login_token(
                        participant_id
                    )

                    if not login_token:
                        st.error("Could not create your private login. Please try again.")
                    else:
                        st.session_state["participant_id"] = participant_id
                        st.session_state["participant_name"] = name.strip()

                        # The player parameter is a private, personal login link.
                        st.query_params["player"] = login_token

                        st.success("Your registration has been saved!")
                        st.rerun()

    # PARTICIPANT GAME AREA
    if "participant_id" in st.session_state:

        participant_name = st.session_state.get("participant_name", "Participant")
        st.write(f"Welcome back, {participant_name}!")

        # DIFFICULTY AND STAKE SELECTION
        if "entry_id" not in st.session_state:

            st.divider()
            st.subheader("Choose Your Challenge")

            difficulty = st.selectbox(
                "Select your difficulty",
                ["Easy", "Challenge"]
            )

            stake = st.number_input(
                "Enter your stake (FCFA)",
                min_value=500,
                step=100
            )

            if difficulty == "Easy":
                multiplier = 1.5
                time_limit = 10
            else:
                multiplier = 2
                time_limit = 15

            total_payout = int(stake * multiplier)
            net_winnings = total_payout - stake

            st.write("Time allowed:", time_limit, "seconds")
            st.write("Potential total payout:", total_payout, "FCFA")
            st.write("Potential net winnings:", net_winnings, "FCFA")

            if st.button("Continue to Payment"):

                entry_id = create_entry(
                    st.session_state["participant_id"],
                    difficulty,
                    int(stake)
                )

                st.session_state["entry_id"] = entry_id

                # Save the active entry in the participant's private URL.
                st.query_params["entry"] = str(entry_id)

                st.rerun()

        # PAYMENT SECTION
        else:

            st.success("Your challenge entry has been created.")

            st.divider()
            st.subheader("💳 Complete Your Payment")

            st.write("Payment method: MTN Mobile Money")
            st.write("Account name: Fabiola Nadyne")
            st.write("MTN MoMo Number: 675899115")

            st.info(
                "Send exactly the amount you selected. "
                "After payment, enter your transaction reference."
            )

            if "payment_id" not in st.session_state:

                with st.form("payment_form"):

                    transaction_reference = st.text_input(
                        "MTN Transaction Reference"
                    )

                    payment_submitted = st.form_submit_button(
                        "Submit Payment Reference"
                    )

                    if payment_submitted:

                        if not transaction_reference.strip():

                            st.error("Please enter your transaction reference.")

                        else:

                            try:

                                payment_id = add_payment(
                                    st.session_state["entry_id"],
                                    transaction_reference.strip()
                                )

                                st.session_state["payment_id"] = payment_id

                                st.success(
                                    "Payment reference submitted. "
                                    "Please wait for verification."
                                )

                                st.rerun()

                            except Exception:

                                st.error(
                                    "This transaction reference may already "
                                    "have been submitted."
                                )

    # ======================================
    # LIVE PARTICIPANT CHALLENGE SCREEN
    # ======================================

    @st.fragment(run_every="1s")
    def challenge_screen():

        entry_id = st.session_state["entry_id"]

        entry_status = get_entry_status(entry_id)

        if not entry_status:
            st.error("Could not find your challenge entry.")
            return

        payment_status = entry_status[0]
        personal_question = entry_status[1]
        answer = entry_status[2]
        result = entry_status[3]
        difficulty = entry_status[4]
        stake = entry_status[5]

        st.divider()
        st.subheader("🎯 Your Personal Challenge")

        # PAYMENT STATUS
        if payment_status == "Pending":

            st.info(
                "Your payment is awaiting administrator verification."
            )
            return

        if payment_status == "Rejected":

            st.error(
                "Your payment was not approved. "
                "Please contact the administrator."
            )
            return

        if payment_status != "Verified":

            st.warning("Your payment status is not yet confirmed.")
            return

        # WAITING FOR QUESTION
        if not personal_question:

            st.info(
                "Your payment has been verified. "
                "The administrator is preparing your personal question."
            )
            return

        # SHOW RESULT
        if result:

            st.divider()

            if result == "Won":

                if difficulty == "Easy":
                    multiplier = 1.5
                else:
                    multiplier = 2

                total_payout = int(stake * multiplier)
                net_winnings = total_payout - stake

                st.success("🎉 Congratulations! You won!")

                st.write("Your total payout:", total_payout, "FCFA")
                st.write("Your net winnings:", net_winnings, "FCFA")

                st.info(
                    "Your payout is awaiting administrator processing."
                )

            else:

                st.error("Unfortunately, you did not win this challenge.")

                st.write("Your stake:", stake, "FCFA")

            st.divider()

            st.write("Thank you for participating in the Christmas Quiz! 🎄")

            st.write("Wishing you a Merry Christmas and a Happy New Year!")

            if st.button("Play Again"):

                st.session_state.pop("entry_id", None)
                st.session_state.pop("payment_id", None)

                # Keep the participant login, but clear the finished entry.
                st.query_params.pop("entry", None)

                st.rerun()

            return

        # START TIMER
        start_timer(entry_id)

        remaining_time = get_remaining_time(entry_id)

        st.write("Difficulty:", difficulty)

        st.write("⏳ Time remaining:")

        st.metric(
            "Seconds",
            max(0, int(remaining_time + 0.999999))
        )

        # TIME EXPIRED
        if remaining_time <= 0:

            submit_answer(entry_id, "")

            st.rerun()

            return

        # DISPLAY QUESTION
        st.subheader("Your Question:")

        st.info(personal_question)

        # ANSWER FORM
        with st.form(f"answer_form_{entry_id}"):

            participant_answer = st.text_input(
                "Enter your answer"
            )

            answer_submitted = st.form_submit_button(
                "Submit My Answer"
            )

            if answer_submitted:

                if not participant_answer.strip():

                    st.warning("Please enter your answer.")

                else:

                    submit_answer(
                        entry_id,
                        participant_answer.strip()
                    )

                    st.rerun()

    # SHOW LIVE CHALLENGE WHEN ENTRY EXISTS
    if "entry_id" in st.session_state:
        challenge_screen()


# ==========================================
# ADMINISTRATOR SECTION
# ==========================================

elif section == "Administrator":

    if "admin_authenticated" not in st.session_state:
        st.session_state.admin_authenticated = False

    # ADMIN LOGIN
    if not st.session_state.admin_authenticated:

        st.subheader("🔐 Administrator Login")

        entered_password = st.text_input(
            "Admin Password",
            type="password"
        )

        if st.button("Login"):

            if entered_password == st.secrets["passwords"]["admin_password"]:

                st.session_state.admin_authenticated = True
                st.rerun()

            else:

                st.error("Incorrect password.")

    # ADMIN DASHBOARD
    else:

        if st.button("🔒 Logout"):

            st.session_state.admin_authenticated = False
            st.rerun()

        st.success("Administrator logged in.")

        st.divider()

        # ======================================
        # AUTOMATICALLY REFRESHING ADMIN SECTION
        # ======================================

        @st.fragment(run_every="5s")
        def live_admin_section():

            # PENDING MTN PAYMENTS
            st.subheader("💳 Pending MTN Payments")

            payments = get_pending_payments()

            if payments:

                st.success(f"{len(payments)} pending payment(s)")

                for payment in payments:

                    payment_id = payment[0]

                    with st.expander(f"Payment #{payment_id}"):

                        st.write("Participant:", payment[1])
                        st.write("Phone:", payment[2])
                        st.write("Difficulty:", payment[3])
                        st.write("Stake:", payment[4], "FCFA")
                        st.write("Reference:", payment[5])

                        col1, col2 = st.columns(2)

                        with col1:

                            if st.button(
                                "Approve Payment",
                                key=f"approve_{payment_id}"
                            ):

                                verify_payment(payment_id, "Verified")

                                st.success("Payment approved!")
                                st.rerun()

                        with col2:

                            if st.button(
                                "Reject Payment",
                                key=f"reject_{payment_id}"
                            ):

                                verify_payment(payment_id, "Rejected")

                                st.warning("Payment rejected!")
                                st.rerun()

            else:

                st.info("No pending payments.")

            # PERSONAL QUESTION ASSIGNMENT
            st.divider()
            st.header("🎯 Assign Personal Questions")

            waiting_entries = get_entries_waiting_for_question()

            if waiting_entries:

                st.success(
                    f"{len(waiting_entries)} participant(s) waiting for questions!"
                )

                for entry in waiting_entries:

                    entry_id = entry[0]
                    participant_name = entry[1]
                    participant_phone = entry[2]
                    difficulty = entry[3]
                    stake = entry[4]

                    with st.expander(
                        f"{participant_name} - {difficulty} - Entry #{entry_id}"
                    ):

                        st.write("Phone:", participant_phone)
                        st.write("Stake:", stake, "FCFA")

                        with st.form(f"personal_question_{entry_id}"):

                            personal_question = st.text_area(
                                "Write this participant's question"
                            )

                            correct_answer = st.text_input(
                                "Enter the correct answer"
                            )

                            assign_button = st.form_submit_button(
                                "Assign Personal Question"
                            )

                            if assign_button:

                                success, message = assign_personal_question(
                                    entry_id,
                                    personal_question,
                                    correct_answer
                                )

                                if success:

                                    st.success(message)
                                    st.rerun()

                                else:

                                    st.error(message)

            else:

                st.info("No verified participants waiting for questions.")

        # RUN LIVE SECTION
        live_admin_section()

        # ======================================
        # PAYOUT MANAGEMENT
        # ======================================

        st.divider()
        st.header("💰 Payout Management")

        payouts = get_all_payouts()

        if payouts:

            for payout in payouts:

                payout_id = payout[0]
                participant_name = payout[1]
                participant_phone = payout[2]
                amount = payout[3]
                status = payout[4]
                transaction_reference = payout[5]
                entry_id = payout[6]

                with st.expander(
                    f"{participant_name} - {amount} FCFA - {status}"
                ):

                    st.write("Phone:", participant_phone)
                    st.write("Payout amount:", amount, "FCFA")
                    st.write("Entry ID:", entry_id)

                    if status == "Pending":

                        payout_reference = st.text_input(
                            "MTN payout transaction reference",
                            key=f"payout_reference_{payout_id}"
                        )

                        if st.button(
                            "Mark as Paid",
                            key=f"mark_paid_{payout_id}"
                        ):

                            if not payout_reference.strip():

                                st.error("Enter the transaction reference.")

                            else:

                                success = mark_payout_paid(
                                    payout_id,
                                    payout_reference.strip()
                                )

                                if success:

                                    st.success("Payout recorded!")
                                    st.rerun()

                                else:

                                    st.error("Could not update payout.")

                    else:

                        st.success("This payout has already been paid.")

                        st.write(
                            "Transaction reference:",
                            transaction_reference
                        )

        else:

            st.info("No payouts recorded yet.")
