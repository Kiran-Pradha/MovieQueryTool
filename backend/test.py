import oracledb

oracledb.init_oracle_client(lib_dir=r"C:\instantclient-basic-windows\instantclient_23_8")

conn = oracledb.connect(
    user="MOVIES_USER",
    password="movies_pass",
    dsn="localhost:1521/XE"
)

print("Connected to:", conn.version)
conn.close()
