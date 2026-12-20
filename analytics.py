from datetime import datetime, date
from sqlalchemy import func
from database import get_session, QueueTicket

def get_daily_summary():
    session = get_session()
    try:
        start = datetime.combine(date.today(), datetime.min.time())
        rows = session.query(QueueTicket).filter(QueueTicket.created_at >= start).all()
        return {
            "total": len(rows),
            "completed": sum(1 for row in rows if row.status == "Completed"),
            "waiting": sum(1 for row in rows if row.status == "Waiting")
        }
    finally:
        session.close()

def get_service_summary():
    session = get_session()
    try:
        rows = session.query(
            QueueTicket.service, func.count(QueueTicket.id)
        ).group_by(QueueTicket.service).all()
        return [{"service": service, "tokens": count} for service, count in rows]
    finally:
        session.close()
