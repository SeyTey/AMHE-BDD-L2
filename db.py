import psycopg2
import psycopg2.extras

def connect():
  conn = psycopg2.connect(
    host="localhost",
    database="projet_bdd_l2",
    user="postgres",
    password="#8hqs6MkK",
    port=5432,
    cursor_factory = psycopg2.extras.NamedTupleCursor
  )
  conn.autocommit = True
  return conn  
