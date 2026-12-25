from controllers.user_controller import get_user
from models import report
from utils.clock import utc_now


def get_summary():
    return report.summary(utc_now())


def get_user_report(user_id):
    """Devolve (usuário, indicadores)."""
    return get_user(user_id), report.user_statistics(user_id, utc_now())
