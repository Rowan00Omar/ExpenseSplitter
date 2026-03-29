import streamlit as st

# --- CORE MATH LOGIC ---


def calculate_settlements(expenses, group_members):
    balances = {member: 0.0 for member in group_members}
    for expense in expenses:
        payer = expense["payer"]
        amount = expense["amount"]
        involved = expense["involved"]

        # Skip invalid entries
        if not involved or amount <= 0:
            continue

        balances[payer] += amount
        split_amount = amount / len(involved)
        for person in involved:
            # Add new people dynamically if they weren't in the initial list
            if person not in balances:
                balances[person] = 0.0
            balances[person] -= split_amount
    return balances


def get_exact_payments(balances):
    debtors = []
    creditors = []

    for person, balance in balances.items():
        if balance < -0.01:
            debtors.append([person, abs(balance)])
        elif balance > 0.01:
            creditors.append([person, balance])

    settlements = []
    i, j = 0, 0

    while i < len(debtors) and j < len(creditors):
        debtor_name, debt_amount = debtors[i]
        creditor_name, credit_amount = creditors[j]

        payment = min(debt_amount, credit_amount)
        settlements.append(
            f"**{debtor_name}** must pay **{creditor_name}** **{payment:.2f} L.E.**")

        debtors[i][1] -= payment
        creditors[j][1] -= payment

        if debtors[i][1] < 0.01:
            i += 1
        if creditors[j][1] < 0.01:
            j += 1

    return settlements


# --- UI FRONTEND ---
st.set_page_config(page_title="Group Expense Splitter", page_icon='💸')
st.title("💸 Group Expense Splitter")
st.write("Track expenses and calculate exactly who owes whom.")

# Initialize temporary 'memory' for this session
if "expenses" not in st.session_state:
    st.session_state.expenses = []

# Section 1: Define the Group
group_members = ["reda", "shaimaa", "rowan"]

st.divider()

left_col, right_col = st.columns(2)

# Section 2: Add Expenses (Left Column)
with left_col:
    st.header("2. Add an Expense")
    if len(group_members) >= 2:
        payer = st.selectbox("Who paid?", group_members)
        amount = st.number_input(
            "How much?", min_value=0.0, format="%.2f", step=0.5)
        involved = st.multiselect(
            "Who was this for?", group_members, default=group_members)
        expense_name = st.text_input("What was it for? (Optional)", "")

        if st.button("➕ Add Expense"):
            if amount > 0 and involved:
                st.session_state.expenses.append({
                    "desc": expense_name,
                    "payer": payer,
                    "amount": amount,
                    "involved": involved
                })
                st.success(f"Added: {payer} paid {amount} L.E.")
            else:
                st.error(
                    "Please enter a valid amount and select at least one person.")
    else:
        st.warning("Please add at least two people to the group.")

# Section 3: View Memory (Right Column)
with right_col:
    st.header("3. Current Expenses")

    # Adding a little container to make it look neat
    with st.container(border=True):
        if st.session_state.expenses:
            for i, exp in enumerate(st.session_state.expenses):
                item_col, btn_col = st.columns([4, 1])
                with item_col:
                    if exp['desc']:
                        st.write(
                            f"**{exp['desc']}**: {exp['payer']} paid **{exp['amount']:.2f} L.E.**")
                    else:
                        st.write(
                            f"No. {i+1}: {exp['payer']} paid **{exp['amount']:.2f} L.E.**")
                    st.caption(f"*(For: {', '.join(exp['involved'])})*")

                with btn_col:
                    # The unique key ensures Streamlit knows exactly which item to delete
                    if st.button("❌", key=f"delete_{i}"):
                        # Remove this specific item
                        st.session_state.expenses.pop(i)
                        st.rerun()
            st.divider()

            if st.button("🗑️ Clear All Expenses"):
                st.session_state.expenses = []
                st.rerun()
        else:
            st.info("No expenses added yet.")

st.divider()

# Section 4: Calculate Final Settlements
st.header("4. How to Settle Up")
if st.button("🧮 Calculate Settlements"):
    if not st.session_state.expenses:
        st.warning("Add some expenses first!")
    else:
        balances = calculate_settlements(
            st.session_state.expenses, group_members)
        settlements = get_exact_payments(balances)

        if not settlements:
            st.success("Everyone is fully settled! Nobody owes anything.")
        else:
            for s in settlements:
                st.info(s)
