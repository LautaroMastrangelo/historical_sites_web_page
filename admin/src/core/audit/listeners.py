from sqlalchemy import event, text
from flask import session
from datetime import datetime, timezone, timedelta
from src.core.database import db
from src.core import auth
from src.core.board.historical_site import HistoricalSite
from src.core.board.historial_sitios import HistoricalSiteAudit, AuditActionType

_processed_operations = set()


def _create_audit_entry(mapper, connection, target, action: AuditActionType):
    """
    Crea entrada de auditoría usando conexión directa (para INSERT/UPDATE/DELETE).
    """
    operation_key = f"{action.value}_{target.id}_{id(target)}"

    if operation_key in _processed_operations:
        return

    try:
        user_email = session.get("user")
        if user_email:
            user = auth.find_user(user_email)
            if user and user.id:
                connection.execute(
                    text(
                        """
                        INSERT INTO historial_sitios_auditoria 
                        (historical_site_id, user_id, action_type, timestamp) 
                        VALUES (:site_id, :user_id, :action_type, :timestamp)
                    """
                    ),
                    {
                        "site_id": target.id,
                        "user_id": user.id,
                        "action_type": action.value,
                        "timestamp": datetime.now(),
                    },
                )
                _processed_operations.add(operation_key)
    except RuntimeError:
        pass


_listeners_registered = False


def _cleanup_processed_operations():
    global _processed_operations
    if len(_processed_operations) > 100:
        _processed_operations.clear()


def register_audit_listeners():
    global _listeners_registered

    if _listeners_registered:
        return

    def audit_wrapper(action):
        def wrapper(m, c, t):
            _cleanup_processed_operations()
            _create_audit_entry(m, c, t, action)

        return wrapper

    event.listen(
        HistoricalSite, "after_insert", audit_wrapper(AuditActionType.CREACION)
    )

    event.listen(HistoricalSite, "after_update", audit_wrapper(AuditActionType.EDICION))

    event.listen(
        HistoricalSite, "before_delete", audit_wrapper(AuditActionType.ELIMINACION)
    )

    _listeners_registered = True
