"""EasyView core modules."""

from core.database import (
    init_db,
    get_db_connection,
    log_staff_availability,
    log_jira_ticket,
    save_credentials,
    get_credentials
)

from core.aggregations import (
    get_hourly_data,
    get_hourly_data_for_date
)

from core.jira_client import JiraClient
from core.graph_client import MSGraphClient

__all__ = [
    "init_db",
    "get_db_connection",
    "log_staff_availability",
    "log_jira_ticket",
    "save_credentials",
    "get_credentials",
    "get_hourly_data",
    "get_hourly_data_for_date",
    "JiraClient",
    "MSGraphClient",
]
