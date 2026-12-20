# Django config package
# Windows 下使用 PyMySQL 替代 mysqlclient
try:
    import pymysql
    pymysql.install_as_MySQLdb()
except ImportError:
    pass
