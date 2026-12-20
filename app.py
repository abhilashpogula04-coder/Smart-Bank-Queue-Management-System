
import streamlit as st
import pandas as pd

from database import init_db, get_session, QueueTicket
from queue_service import (
    create_ticket,
    get_queue,
    call_next_ticket,
    update_ticket_status,
    get_ticket,
)
from predictor import estimate_wait_minutes
from analytics import get_daily_summary, get_service_summary


# =====================================================
# CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Smart Bank Queue Management",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

BANKING_SERVICES = [
    "Cash Deposit",
    "Cash Withdrawal",
    "Account Opening",
    "Cheque Services",
    "Loan Enquiry",
    "Other Banking Services"
]

PRIORITIES = [
    "Normal",
    "Senior Citizen",
    "Accessibility Assistance"
]

init_db()


# =====================================================
# CUSTOM DESIGN
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #f3f6fb;
}

.block-container {
    max-width: 1450px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

h1, h2, h3 {
    color: #17365d;
    font-weight: 750;
}

.hero {
    background: linear-gradient(120deg, #102c54, #1769aa, #2585c7);
    padding: 30px;
    border-radius: 18px;
    margin-bottom: 25px;
    box-shadow: 0 8px 25px rgba(16,44,84,0.15);
}

.hero h1 {
    color: white !important;
    font-size: 30px;
    margin: 0;
}

.hero p {
    color: #dcecff !important;
    margin-top: 10px;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #102c54, #174d80);
}

[data-testid="stSidebar"] * {
    color: white;
}

[data-testid="stMetric"] {
    background: white;
    padding: 18px;
    border-radius: 14px;
    border: 1px solid #e1e8f0;
    box-shadow: 0 4px 12px rgba(20,50,90,0.05);
}

.stButton > button,
.stFormSubmitButton > button {
    background: linear-gradient(100deg, #1769aa, #2585c7);
    color: white;
    border: none;
    border-radius: 9px;
    min-height: 42px;
    font-weight: 650;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: #102c54;
    color: white;
    border: none;
}

[data-testid="stForm"] {
    background: white;
    padding: 22px;
    border-radius: 14px;
    border: 1px solid #e1e8f0;
}

[data-testid="stDataFrame"] {
    border-radius: 12px;
}

.section-card {
    background: white;
    padding: 20px;
    border-radius: 14px;
    border: 1px solid #e1e8f0;
    margin-bottom: 15px;
}

.footer {
    text-align: center;
    color: #8795a8;
    font-size: 12px;
    padding: 15px;
}

hr {
    border-color: #dce5f0;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# HEADER
# =====================================================

st.markdown("""
<div class="hero">
    <div style="font-size:12px; letter-spacing:2px; color:#cde5ff;">
        SMART BANKING SOLUTIONS
    </div>
    <h1>🏦 Smart Bank Queue Management System</h1>
    <p>Intelligent queue management | Live token tracking | AI waiting-time prediction</p>
</div>
""", unsafe_allow_html=True)


# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:

    st.markdown("""
    <div style="text-align:center;padding:20px 5px;">
        <div style="font-size:48px;">🏦</div>
        <h2 style="color:white;">SMART BANK</h2>
        <p style="font-size:11px;letter-spacing:2px;">
            QUEUE MANAGEMENT
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    menu = st.radio(
        "MAIN MENU",
        [
            "Customer Token",
            "Live Queue",
            "Staff Dashboard",
            "Analytics"
        ]
    )

    st.divider()

    st.caption("Smart Banking Solutions")
    st.caption("Version 2.0")


# =====================================================
# HELPER FUNCTIONS
# =====================================================

def show_queue_metrics(queue):

    waiting = [
        t for t in queue
        if t.status == "Waiting"
    ]

    serving = [
        t for t in queue
        if t.status == "Serving"
    ]

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Active Tokens", len(waiting) + len(serving))
    col2.metric("Waiting Customers", len(waiting))
    col3.metric("Currently Serving", len(serving))


def get_serving_records():

    session = get_session()

    try:
        records = (
            session.query(QueueTicket)
            .filter_by(status="Serving")
            .order_by(QueueTicket.created_at)
            .all()
        )

        return [
            {
                "id": item.id,
                "token": item.token_number,
                "service": item.service
            }
            for item in records
        ]

    finally:
        session.close()


# =====================================================
# 1. CUSTOMER TOKEN
# =====================================================

if menu == "Customer Token":

    st.header("🎫 Generate Your Queue Token")

    st.write(
        "Enter your details below to generate a banking service token."
    )

    with st.form("customer_form"):

        customer_name = st.text_input(
            "Customer Name",
            placeholder="Enter your name"
        )

        service = st.selectbox(
            "Select Banking Service",
            BANKING_SERVICES
        )

        priority = st.selectbox(
            "Customer Priority",
            PRIORITIES
        )

        submitted = st.form_submit_button(
            "🎟️ Generate Token",
            type="primary",
            use_container_width=True
        )

    if submitted:

        try:
            ticket = create_ticket(
                customer_name.strip() or "Guest",
                service,
                priority
            )

            token_number = ticket.token_number
            position = ticket.position

            estimate = estimate_wait_minutes(
                service,
                position
            )

            st.success("Your token has been generated successfully!")

            st.markdown("### Your Token Details")

            col1, col2, col3 = st.columns(3)

            col1.metric("Token Number", token_number)
            col2.metric("Queue Position", position)
            col3.metric("Estimated Waiting", f"{estimate} min")

            st.info(
                "Please wait until your token is called by the bank staff."
            )

        except Exception as e:
            st.error(f"Unable to generate token: {e}")

    st.divider()

    st.header("🔍 Check Your Token")

    token_lookup = st.text_input(
        "Enter your token number",
        placeholder="Example: B001"
    )

    if st.button("Check Token Status"):

        if not token_lookup.strip():

            st.warning("Please enter a token number.")

        else:

            try:
                found = get_ticket(
                    token_lookup.strip().upper()
                )

                if found:

                    col1, col2, col3 = st.columns(3)

                    col1.metric("Token", found.token_number)
                    col2.metric("Status", found.status)
                    col3.metric("Service", found.service)

                    if found.status == "Waiting":
                        st.info(
                            f"Your queue position is {found.position}."
                        )

                    elif found.status == "Serving":
                        st.success(
                            "Your turn has arrived. Please visit the counter."
                        )

                    elif found.status == "Completed":
                        st.success("Your service is completed.")

                    elif found.status == "Cancelled":
                        st.warning("This token has been cancelled.")

                    st.caption(
                        "Created: " +
                        found.created_at.strftime("%d-%m-%Y %I:%M %p")
                    )

                else:
                    st.error("Token not found.")

            except Exception as e:
                st.error(f"Unable to check token: {e}")


# =====================================================
# 2. LIVE QUEUE
# =====================================================

elif menu == "Live Queue":

    st.header("📋 Live Queue Management")

    st.write(
        "Monitor all active customers and their queue positions."
    )

    try:

        queue = get_queue()

        show_queue_metrics(queue)

        if queue:

            queue_data = []

            for ticket in queue:

                queue_data.append({
                    "Token": ticket.token_number,
                    "Customer": ticket.customer_name,
                    "Service": ticket.service,
                    "Priority": ticket.priority,
                    "Position": ticket.position,
                    "Status": ticket.status
                })

            df = pd.DataFrame(queue_data)

            st.markdown("### Current Queue")

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info("No customers are currently in the queue.")

    except Exception as e:
        st.error(f"Unable to load queue: {e}")

    if st.button("🔄 Refresh Queue"):
        st.rerun()


# =====================================================
# 3. STAFF DASHBOARD
# =====================================================

elif menu == "Staff Dashboard":

    st.header("👨‍💼 Staff Dashboard")

    st.write(
        "Manage customer tokens and banking service requests."
    )

    try:

        queue = get_queue()

        show_queue_metrics(queue)

        waiting = [
            t for t in queue
            if t.status == "Waiting"
        ]

        if waiting:

            next_customer = waiting[0]

            st.info(
                f"Next Customer: **{next_customer.token_number}** | "
                f"{next_customer.service} | {next_customer.priority}"
            )

        else:

            st.info("There are no waiting customers.")

        st.divider()

        st.subheader("📢 Call Next Customer")

        if st.button("Call Next Token", type="primary"):

            try:

                called = call_next_ticket()

                if called:

                    # Supports either a token string or a ticket object.
                    token_number = (
                        called if isinstance(called, str)
                        else called.token_number
                    )

                    st.success(
                        f"Now serving token {token_number}."
                    )

                    st.rerun()

                else:

                    st.warning("No waiting tokens available.")

            except Exception as e:
                st.error(f"Unable to call next token: {e}")

        st.divider()

        st.subheader("✅ Currently Serving")

        serving = get_serving_records()

        if serving:

            for ticket in serving:

                col1, col2 = st.columns([3, 1])

                with col1:

                    st.markdown(
                        f"**{ticket['token']}**"
                    )

                    st.caption(ticket["service"])

                with col2:

                    if st.button(
                        "Complete",
                        key=f"complete_{ticket['id']}"
                    ):

                        try:

                            update_ticket_status(
                                ticket["id"],
                                "Completed"
                            )

                            st.success("Service completed!")

                            st.rerun()

                        except Exception as e:
                            st.error(f"Unable to complete service: {e}")

        else:

            st.info("No customers are currently being served.")

        st.divider()

        st.subheader("❌ Cancel Customer Token")

        cancel_token = st.text_input(
            "Enter token number to cancel",
            placeholder="Example: B001"
        )

        if st.button("Cancel Token"):

            if not cancel_token.strip():

                st.warning("Enter a token number.")

            else:

                try:

                    ticket = get_ticket(
                        cancel_token.strip().upper()
                    )

                    if ticket and ticket.status in ("Waiting", "Serving"):

                        ticket_id = ticket.id

                        update_ticket_status(
                            ticket_id,
                            "Cancelled"
                        )

                        st.success("Token cancelled successfully.")

                        st.rerun()

                    else:

                        st.error("Active token not found.")

                except Exception as e:
                    st.error(f"Unable to cancel token: {e}")

    except Exception as e:
        st.error(f"Unable to load staff dashboard: {e}")


# =====================================================
# 4. ANALYTICS
# =====================================================

elif menu == "Analytics":

    st.header("📊 Banking Queue Analytics")

    st.write(
        "View daily queue performance and service demand."
    )

    try:

        summary = get_daily_summary()

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Today's Total Tokens",
            summary["total"]
        )

        col2.metric(
            "Completed Tokens",
            summary["completed"]
        )

        col3.metric(
            "Waiting Customers",
            summary["waiting"]
        )

        st.divider()

        st.subheader("📈 Service Statistics")

        service_data = get_service_summary()

        if service_data:

            service_df = pd.DataFrame(service_data)

            if "service" in service_df.columns:

                numeric_columns = service_df.select_dtypes(
                    include="number"
                ).columns.tolist()

                if numeric_columns:

                    chart_df = service_df.set_index("service")

                    st.bar_chart(
                        chart_df[numeric_columns]
                    )

            st.dataframe(
                service_df,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info(
                "No analytics data available. Generate some tokens first."
            )

    except Exception as e:
        st.error(f"Unable to load analytics: {e}")


# =====================================================
# FOOTER
# =====================================================

st.divider()

st.markdown("""
<div class="footer">
    🏦 Smart Bank Queue Management System<br>
    Academic Project | Smart Banking Solutions
</div>
""", unsafe_allow_html=True)
