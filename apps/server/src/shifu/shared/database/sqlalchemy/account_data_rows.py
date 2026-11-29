from datetime import date, datetime
from decimal import Decimal
from typing import Any, cast

from sqlalchemy import Select
from sqlalchemy.orm import Session as SqlalchemySession

from shifu.shared.database.sqlalchemy.serialization import Serialization


class AccountDataRows:
    """Turn selected columns into JSON-ready records for an account data export."""

    @staticmethod
    def read(
        session: SqlalchemySession, statement: Select[Any]
    ) -> list[dict[str, object]]:
        return [
            {
                str(key): AccountDataRows.to_json_value(value)
                for key, value in row.items()
            }
            for row in session.execute(statement).mappings()
        ]

    @staticmethod
    def to_json_value(value: object) -> object:
        if isinstance(value, datetime):
            return value.isoformat()
        if isinstance(value, date):
            return value.isoformat()
        if isinstance(value, Decimal):
            return float(value)
        if isinstance(value, list | tuple):
            items = cast('list[object] | tuple[object, ...]', value)
            return [AccountDataRows.to_json_value(item) for item in items]
        if isinstance(value, dict):
            entries = cast('dict[object, object]', value)
            return {
                str(key): AccountDataRows.to_json_value(item)
                for key, item in entries.items()
            }
        return Serialization.serialize_value(value)
