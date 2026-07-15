import sqlite3

connection=sqlite3.connect("student.db")

cursor=connection.cursor()

# create the table

table_info="""
create table STUDENT(NAME  VARCHAR(25),CLASS VARCHAR(25),SECTION VARCHAR(25), MARKS INT)
"""


cursor.execute(table_info)

#INSERT SOME MORE RECORDS

cursor.execute("""
Insert into STUDENT values('Shantanu','GENAI','A',90)
""")


cursor.execute("""
Insert into STUDENT values('Harsh','Frontend','B',80)
""")


cursor.execute("""
Insert into STUDENT values('Sahil','Cloud','C',85)
""")


## display all records.

print("Records")
data=cursor.execute("""
Select * from STUDENT
""")

for row in data:
    print(row)

connection.commit()
connection.close()