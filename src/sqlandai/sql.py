import sqlite3 #default with python

##Connect to sqlite
connection=sqlite3.connect("student.db")

##Create a cursor object to insert record,create table, retrieve
cursor=connection.cursor()

## create the table
table_info="""
Create table STUDENT(NAME VARCHAR(25),CLASS VARCHAR(25),
SECTION VARCHAR(25),MARKS INT);
"""
cursor.execute(table_info)

##Insert some more records
cursor.execute('''Insert Into STUDENT values('Raj','Java','A',90)''')
cursor.execute('''Insert Into STUDENT values('Shruthi','Python','B',80)''')
cursor.execute('''Insert Into STUDENT values('Riya','Python','C',92)''')
cursor.execute('''Insert Into STUDENT values('Pranshu','Instagram','D',82)''')
cursor.execute('''Insert Into STUDENT values('Eeshwar','Scam','A',100)''')
cursor.execute('''Insert Into STUDENT values('Sahana','Bharatnatyam','D',82)''')
cursor.execute('''Insert Into STUDENT values('Sweety','Bakar','A',100)''')
cursor.execute('''Insert Into STUDENT values('Thilak','Statistics','A',95)''')
##Display all the records
print("The inserted records are")

data=cursor.execute('''Select * From STUDENT''')

for row in data:
    print(row)

##Close the connection
connection.commit()
connection.close()