import uuid

from database.db import conn, cursor


def create_business(
    business_name,
    business_type,
    owner_name,
    email,
    phone="",
    address=""
):
    business_id = str(uuid.uuid4())

    cursor.execute(
        """
        INSERT INTO businesses(
            business_id,
            business_name,
            business_type,
            owner_name,
            email,
            phone,
            address
        )
        VALUES(?,?,?,?,?,?,?)
        """,
        (
            business_id,
            business_name,
            business_type,
            owner_name,
            email,
            phone,
            address
        )
    )

    conn.commit()

    return business_id


def get_business(business_id):

    cursor.execute(
        """
        SELECT *
        FROM businesses
        WHERE business_id = ?
        """,
        (business_id,)
    )

    return cursor.fetchone()


def get_business_by_email(email):

    cursor.execute(
        """
        SELECT *
        FROM businesses
        WHERE email = ?
        """,
        (email,)
    )

    return cursor.fetchone()


def get_all_businesses():

    cursor.execute(
        """
        SELECT *
        FROM businesses
        ORDER BY business_name
        """
    )

    return cursor.fetchall()