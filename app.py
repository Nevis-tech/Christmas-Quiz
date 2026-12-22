import streamlit as st

from database import (
    get_pending_payments,
    verify_payment,
    get_entries_waiting_for_question,
    assign_personal_question,
    add_personal_question_columns,
    create_payouts_table,
    get_all_payouts,
    mark_payout_paid
)

# Page configuration
st.set_page_config(
    page_title="Christmas Quiz Admin",
    page_icon="🎄",
    layout="wide"
)


# Admin Login Protection

if "admin_authenticated" not in st.session_state:
    st.session_state.admin_authenticated = False

if not st.session_state.admin_authenticated:

    st.title("🔐 Admin Login")
    st.write("Please enter your administrator password.")

    entered_password = st.text_input(
        "Admin Password",
        type="password"
    )

    if st.button("Login"):

        if entered_password == st.secrets["passwords"]["admin_password"]:
            st.session_state.admin_authenticated = True
            st.success("Login successful!")
            st.rerun()

        else:
            st.error("Incorrect password. Try again.")

    st.stop()

# Admin Logout

if st.button("🔒 Logout"):
    st.session_state.admin_authenticated = False
    st.rerun()

#upgrade dataset
add_personal_question_columns()
create_payouts_table()

# Dashboard title
st.title("🎄 Christmas Quiz Admin Dashboard")

st.write("Manage participants and payments.")

st.divider()

# Dashboard section
st.subheader("Pending MTN Payments")

# Retrieve pending payments
payments = get_pending_payments()

if payments:
   st.success(f"{len(payments)} pending payment(s)")

   for payment in payments:

        payment_id = payment[0]

        st.divider()

        st.write(f"Participant: {payment[1]}")
        st.write(f"Phone: {payment[2]}")
        st.write(f"Difficulty: {payment[3]}")
        st.write(f"Stake: {payment[4]} FCFA")
        st.write(f"Reference: {payment[5]}")

        col1, col2 = st.columns(2)

        with col1:
            if st.button("Approve Payment", key=f"approve_{payment_id}"):
                verify_payment(payment_id, "Verified")
                st.success("Payment approved!")
                st.rerun()

        with col2:
            if st.button("Reject Payment", key=f"reject_{payment_id}"):
                verify_payment(payment_id, "Rejected")
                st.warning("Payment rejected!")
                st.rerun()

else:
    st.info("There are currently no pending payments.")


# Personal Question Assignment

st.divider()
st.header("🎯 Assign Personal Questions")

waiting_entries = get_entries_waiting_for_question()

if waiting_entries:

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
            st.write("Difficulty:", difficulty)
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
    st.info(
        "No verified participants are waiting for personal questions."
    )



# Payout Management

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
            st.write("Status:", status)

            if status == "Pending":

                payout_reference = st.text_input(
                    "Enter MTN payout transaction reference",
                    key=f"payout_reference_{payout_id}"
                )

                if st.button(
                    "Mark as Paid",
                    key=f"mark_paid_{payout_id}"
                ):

                    if not payout_reference.strip():
                        st.error("Please enter the transaction reference.")

                    else:
                        success = mark_payout_paid(
                            payout_id,
                            payout_reference.strip()
                        )

                        if success:
                            st.success("Payout recorded successfully!")
                            st.rerun()
                        else:
                            st.error("Could not update this payout.")

            else:
                st.success("This payout has already been paid.")
                st.write("Transaction reference:", transaction_reference)

else:
    st.info("No payouts have been recorded yet.")

