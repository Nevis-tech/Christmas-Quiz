import streamlit as st
import time
#from database import get_or_create_participant, create_entry, add_payment, get_personal_question
from database import (
    get_or_create_participant,
    create_entry,
    add_payment,
    get_personal_question,
    start_timer,
    get_remaining_time,
    submit_answer,
    get_entry_status,
    add_timer_column
)

# Page configuration
st.set_page_config(
    page_title="Christmas Quiz",
    page_icon="🎄",
    layout="centered"
)

add_timer_column()

# Page heading
st.title("🎄 Christmas Quiz")
st.subheader("Welcome! Are you ready for the challenge?")

st.write(
    "Register below to participate in the Christmas Quiz."
)

st.divider()

# Registration form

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
            st.session_state["participant_id"] = participant_id
            st.session_state["participant_name"] = name.strip()
            st.success("Your registration has been saved!")

            st.write("Participant ID:", participant_id)
            st.write("Name:", name)
            st.write("Phone:", phone)


# Difficulty and stake selection

if "participant_id" in st.session_state:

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

            st.success("Your challenge entry has been created!")
            st.write("Entry ID:", entry_id)

    else:
        st.success("Your challenge entry has already been created.")
        st.write("Entry ID:", st.session_state["entry_id"])


# Payment section

if "entry_id" in st.session_state:

    st.divider()
    st.subheader("💳 Complete Your Payment")

    st.write("Payment method: MTN Mobile Money")

    st.markdown("### Payment Details")

    st.write("**Account name:** Fabiola Nadyne")

    st.write("**MTN MoMo Number:** 675899115")

    st.info(
        "Send exactly the amount you selected to this number. "
        "After payment, enter your transaction reference below."
    )

    st.warning(
        "Only submit a transaction reference after you have "
        "actually completed the payment."
    )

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
                        "Payment reference submitted! "
                        "Please wait for administrator verification."
                    )

                except Exception:
                    st.error(
                        "This transaction reference may already "
                        "have been submitted. Please check it."
                    )



# Check payment and question status

#if "entry_id" in st.session_state:
#
#   st.divider()
#    st.subheader("🎄 Your Challenge Status")
#
#    entry_status = get_entry_status(
#        st.session_state["entry_id"]
#    )
#
#    if entry_status is None:
#        st.error("We could not find your challenge entry.")
#
#    else:
#        payment_status, personal_question, answer, result = entry_status
#
#        if payment_status == "Pending":
#            st.warning(
#                "Your payment is awaiting verification. "
#                "Please wait while the administrator checks it."
#            )
#
#       elif payment_status == "Rejected":
 #           st.error(
 #               "Your payment was not verified. "
#                "Please contact the administrator."
#            )
#
#        elif payment_status == "Verified":
#
#            if not personal_question:
#               st.info(
#                   "Your personal question is being prepared. "
#                    "Please check again shortly."
#                )
#
#            elif answer is None and result is None:
#                st.success("Your payment is verified.")
#                st.info(
#                    "Your personal question is ready!"
#                )
#
#            else:
#                st.info("Your challenge has already been completed.")
#                st.write("Result:", result)


# Live participant challenge screen

@st.fragment(run_every="1s")
def challenge_screen():

    entry_id = st.session_state["entry_id"]

    st.divider()
    st.subheader("🎄 Your Christmas Challenge")

    entry_status = get_entry_status(entry_id)

    if entry_status is None:
        st.error("Challenge entry not found.")
        return

    #payment_status, personal_question, answer, result = entry_status
    payment_status, personal_question, answer, result, difficulty, stake = entry_status

    # Payment status
    if payment_status == "Pending":
        st.warning("Your payment is awaiting verification.")
        st.info("Please wait while the administrator checks your payment.")
        return

    if payment_status == "Rejected":
        st.error("Your payment was not verified.")
        st.info("Please contact the administrator.")
        return

    if payment_status != "Verified":
        st.warning("Your entry is not ready.")
        return

    # Wait for administrator to assign a question
    if not personal_question:
        st.success("Your payment has been verified!")
        st.info("Your personal question is being prepared.")
        return

    # Display completed result
#    if result is not None:
#        st.success("Your challenge has ended!")
#        st.write("Your answer:", answer if answer else "No answer submitted.")
#
#        if result == "Won":
#            st.success("🎉 Congratulations! You won!")
#        elif result == "Lost":
#            st.error("Your answer was incorrect.")
#        elif result == "Timed Out":
#            st.error("Your time expired!")
#
#        st.write("Result:", result)
#        return


    # Display completed result
#    if result is not None:
#
#        st.success("🎄 Your challenge has ended!")
#
#        st.subheader("Your Question")
#        st.write(personal_question)
#
#        st.write("**Your answer:**", answer if answer else "No answer submitted.")
#
#        st.write("**Difficulty:**", difficulty)
#        st.write("**Your stake:**", f"{stake:,} FCFA")
#
#        multiplier = 1.5 if difficulty == "Easy" else 2
#
#        if result == "Won":
#            total_payout = int(stake * multiplier)
#            net_winnings = total_payout - stake
#
#            st.success("🎉 Congratulations! You won!")
#
#            st.metric(
#                "Total potential payout",
#                f"{total_payout:,} FCFA"
#            )
#
#            st.write(
#                f"**Net winnings:** {net_winnings:,} FCFA"
#            )
#
#            st.info("Your payout will be handled by the administrator.")
#
#        elif result == "Lost":
#            st.error("Sorry! Your answer was incorrect.")
#            st.write(f"**Amount lost:** {stake:,} FCFA")
#
#        elif result == "Timed Out":
#            st.error("Your time expired!")
#            st.write(f"**Amount lost:** {stake:,} FCFA")
#
#        st.write("**Final result:**", result)
#
#        return
#
 #       st.divider()
#
#        if st.button("🔄 Play Again", use_container_width=True):
#
#            st.session_state.pop("entry_id", None)
#            st.session_state.pop("payment_id", None)
#
#            st.rerun()


    # Display completed result
    if result is not None:

        st.success("🎄 Your challenge has ended!")

        st.subheader("Your Question")
        st.write(personal_question)

        st.write("**Your answer:**", answer if answer else "No answer submitted.")
        st.write("**Difficulty:**", difficulty)
        st.write("**Your stake:**", f"{stake:,} FCFA")

        multiplier = 1.5 if difficulty == "Easy" else 2

        if result == "Won":
            total_payout = int(stake * multiplier)
            net_winnings = total_payout - stake

            st.success("🎉 Congratulations! You won!")

            st.metric(
                "Total potential payout",
                f"{total_payout:,} FCFA"
            )

            st.write(f"**Net winnings:** {net_winnings:,} FCFA")
            st.info("Your payout will be handled by the administrator.")

        elif result == "Lost":
            st.error("Sorry! Your answer was incorrect.")
            st.write(f"**Amount lost:** {stake:,} FCFA")

        elif result == "Timed Out":
            st.error("Your time expired!")
            st.write(f"**Amount lost:** {stake:,} FCFA")

        st.write("**Final result:**", result)

        st.divider()

        st.markdown(
            """
            <div style="text-align: center; padding: 20px;">
                <h2>🎄 Merry Christmas! 🎅</h2>
                <h3>✨ Happy New Year! 🎆</h3>
                <p>Thank you for participating in our Christmas Quiz.</p>
                <p>Wishing you joy, love and happiness!</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        if st.button("🎁 Play Again", use_container_width=True):

            st.session_state.pop("entry_id", None)
            st.session_state.pop("payment_id", None)

            st.rerun()

        return

        st.divider()

        if st.button("🔄 Play Again", use_container_width=True):
            st.session_state.pop("entry_id", None)
            st.session_state.pop("payment_id", None)
            st.rerun()

        return


    # Start timer only once
    start_timer(entry_id)

    # Get remaining time
    remaining = get_remaining_time(entry_id)

    if remaining is None:
        st.error("Unable to start your challenge timer.")
        return

    # Automatically record timeout
    if remaining <= 0:
        submit_answer(entry_id, "")
        st.rerun()
        return

    # Display question and timer
    question_data = get_personal_question(entry_id)

    if question_data is None:
        st.error("Your question is not available.")
        return

    question, difficulty = question_data

    st.success("Your payment is verified!")
    st.write("Difficulty:", difficulty)

    st.subheader("Your Question")
    st.write(question)

    st.metric("⏳ Time Remaining", f"{remaining} seconds")

    # Answer form
    with st.form("answer_form"):

        user_answer = st.text_input("Your answer")

        answer_submitted = st.form_submit_button("Submit Answer")

        if answer_submitted:

            if not user_answer.strip():
                st.warning("Please enter your answer.")
            else:
                response = submit_answer(entry_id, user_answer)

                if response == "Won":
                    st.success("Congratulations! You won!")
                elif response == "Lost":
                    st.error("Sorry, your answer was incorrect.")
                elif response == "Time expired":
                    st.error("Your time has expired.")
                else:
                    st.warning(response)

                st.rerun()


# Show the challenge screen when an entry exists

if "entry_id" in st.session_state:
    challenge_screen()




