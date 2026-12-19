# Lets Django talk to MySQL through PyMySQL. Ignored if PyMySQL is not installed (SQLite).
try:
    import pymysql
    pymysql.version_info = (2, 2, 1, "final", 0)
    pymysql.install_as_MySQLdb()
except ImportError:
    pass