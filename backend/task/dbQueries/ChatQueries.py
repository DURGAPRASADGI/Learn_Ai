
GET_CHAT_MESSAGES = """
    SELECT user_role, message
    FROM chat_messages
"""

INSERT_CHAT_MESSAGE = """
    INSERT INTO chat_messages(user_role, message)
    VALUES (%s, %s)
"""

DELETE_CHAT_MESSAGES = """
    DELETE FROM chat_messages
"""
