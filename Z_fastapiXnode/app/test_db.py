from db import myengine

try:
    connection = myengine.connect()
    print("db connected successfully!")
    connection.close()
except Exception as e:
    print(e)