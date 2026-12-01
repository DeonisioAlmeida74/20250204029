"""Use PyMySQL as the MySQL/MariaDB driver (pure Python, easy to install on Windows)."""
try:
    import pymysql

    pymysql.install_as_MySQLdb()
except ImportError:  # SQLite mode does not need it
    pass

# XAMPP ships MariaDB 10.4, but recent Django versions ask for MariaDB 10.5/10.6+.
# This project only uses basic features, so we let it run on MariaDB 10.4
# (no need to upgrade XAMPP). Newer servers are not affected.
try:
    from django.db.backends.mysql.base import DatabaseWrapper
    from django.db.backends.mysql.features import DatabaseFeatures
    from django.db.utils import NotSupportedError

    # 1) Accept MariaDB 10.4 in the version check.
    _original_check = DatabaseWrapper.check_database_version_supported

    def _relaxed_check(self):
        try:
            _original_check(self)
        except NotSupportedError:
            if self.mysql_is_mariadb and self.mysql_version >= (10, 4):
                return
            raise

    DatabaseWrapper.check_database_version_supported = _relaxed_check

    # 2) INSERT ... RETURNING only exists from MariaDB 10.5. On 10.4 Django must use
    #    the classic "last insert id" instead (otherwise: SQL syntax error near RETURNING).
    DatabaseFeatures.can_return_columns_from_insert = property(
        lambda self: self.connection.mysql_is_mariadb and self.connection.mysql_version >= (10, 5)
    )
except Exception:  # SQLite mode or driver not installed: nothing to relax
    pass
