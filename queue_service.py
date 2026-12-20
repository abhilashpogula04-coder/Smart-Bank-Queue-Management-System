from datetime import datetime, date
from database import get_session, QueueTicket

def _next_token(session):
    today_prefix = "B"
    count = session.query(QueueTicket).filter(
        QueueTicket.created_at >= datetime.combine(date.today(), datetime.min.time())
    ).count()
    return f"{today_prefix}{count + 1:03d}"

def _refresh_positions(session):
    waiting = session.query(QueueTicket).filter_by(status="Waiting").order_by(
        QueueTicket.created_at.asc()
    ).all()
    for index, ticket in enumerate(waiting, start=1):
        ticket.position = index
    session.commit()

def create_ticket(customer_name, service, priority="Normal"):
    session = get_session()
    try:
        token = _next_token(session)
        ticket = QueueTicket(
            token_number=token, customer_name=customer_name,
            service=service, priority=priority, status="Waiting"
        )
        session.add(ticket)
        session.commit()
        session.refresh(ticket)
        _refresh_positions(session)
        session.refresh(ticket)
        return ticket
    finally:
        session.close()

def get_queue():
    session = get_session()
    try:
        _refresh_positions(session)
        return session.query(QueueTicket).filter(
            QueueTicket.status.in_(["Waiting", "Serving"])
        ).order_by(QueueTicket.created_at.asc()).all()
    finally:
        session.close()


def call_next_ticket():
    session = get_session()

    try:
        ticket = session.query(QueueTicket).filter_by(
            status="Waiting"
        ).order_by(
            QueueTicket.created_at.asc()
        ).first()

        if ticket:
            ticket.status = "Serving"
            ticket.called_at = datetime.now()

            # Save the token number before closing the session
            token_number = ticket.token_number

            session.commit()

            _refresh_positions(session)

            return token_number

        return None

    finally:
        session.close()


def update_ticket_status(ticket_id, status):
    session = get_session()
    try:
        ticket = session.get(QueueTicket, ticket_id)
        if ticket:
            ticket.status = status
            if status == "Completed":
                ticket.completed_at = datetime.now()
            session.commit()
            _refresh_positions(session)
            return True
        return False
    finally:
        session.close()

def get_ticket(token_number):
    session = get_session()
    try:
        return session.query(QueueTicket).filter_by(token_number=token_number).first()
    finally:
        session.close()
