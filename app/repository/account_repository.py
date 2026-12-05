from datetime import datetime
from uuid import UUID

from psycopg.rows import class_row
from psycopg_pool import ConnectionPool

from app.model.account import Account


class AccountRepository:

    def __init__(self, pool: ConnectionPool):
        self._pool = pool

    def find_by_email(self, email: str) -> Account | None:
        with self._pool.connection() as connection, connection.cursor(row_factory=class_row(Account)) as cursor:
            cursor.execute(
                "SELECT id, password_hash, active, locked_until FROM account WHERE lower(email) = lower(%s)",
                (email,))
            return cursor.fetchone()

    # One statement, so simultaneous attempts are all counted; locking restarts the count
    def register_failure(self, account_id: UUID, max_attempts: int, lock_until: datetime) -> None:
        with self._pool.connection() as connection:
            connection.execute(
                """
                UPDATE account SET
                    locked_until = CASE WHEN failed_attempts + 1 >= %(max)s THEN %(until)s ELSE locked_until END,
                    failed_attempts = CASE WHEN failed_attempts + 1 >= %(max)s THEN 0 ELSE failed_attempts + 1 END
                WHERE id = %(id)s
                """,
                {"max": max_attempts, "until": lock_until, "id": account_id})

    def clear_failures(self, account_id: UUID) -> None:
        with self._pool.connection() as connection:
            connection.execute("UPDATE account SET failed_attempts = 0, locked_until = NULL WHERE id = %s",
                               (account_id,))
