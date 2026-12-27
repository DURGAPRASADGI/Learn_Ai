from task.model.askQues import askQues
from task.config.database import getCon
from task.model.chatResponse import chatResponse
from task.dbQueries.ChatQueries import GET_CHAT_MESSAGES, INSERT_CHAT_MESSAGE 


def getData():
    con=getCon();
    cursor=con.cursor();
    cursor.execute(GET_CHAT_MESSAGES)
    data=cursor.fetchall();
    result=[]
    for row in data:
        result.append(chatResponse(role=row[0],message=row[1]))
    cursor.close();
    con.close()
    return result;

def saveMessage(ask:askQues):
    con=getCon()
    cursor=con.cursor()
    cursor.execute(INSERT_CHAT_MESSAGE,(ask.role,ask.content))
    con.commit();
    cursor.close();
    con.close();
    