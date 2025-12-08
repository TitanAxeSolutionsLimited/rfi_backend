import time

from flask import Flask, request, jsonify
import requests
import psycopg2
from psycopg2 import Error

import json
import traceback
import pytz
from datetime import datetime
from flask_cors import CORS
import pandas as pd
import pandas
from datetime import datetime
import uuid

eastern = pytz.timezone('US/Eastern')

app = Flask(__name__)
CORS(app, methods=["GET", "POST", "PUT", "DELETE"],origins=["*"])



def get_country_list():
    global connection, cursor
    try:
        connection = psycopg2.connect(
            user="stifle",
            password="stifle+1234",
            host="78.46.87.50",
            port="5432",
            database="stifle_db"
        )

        cursor = connection.cursor()

        # SQL statement to select username and password from the users table
        # select_query = """select sd.site_name ,cd.client_name from postgres.public.site_details sd
        #     left join postgres.public.client_details cd
        #     on cd.client_id=sd.client_id"""
        
        select_query="""select country_name from stifle_db.public.countries"""

        # Execute the SELECT query with username and password parameters
        cursor.execute(select_query)

        # Fetch a single row (if exists)
        rows = cursor.fetchall()

        temp_list=[]
        for row in rows:
            temp_list.append(row)

        return jsonify({'countries': temp_list})

    except Exception as e:
        print("Error:", e)
        print(traceback.format_exc())
        return jsonify({'countries':[]})

    finally:
        if connection:
            cursor.close()
            connection.close()
            print("PostgreSQL connection is closed")




def get_db_connection():
    return psycopg2.connect(
        host="78.46.87.50",
        database="stifle_db",
        user="stifle",
        password="stifle+1234"
    )



# Map payload to DB fields
# Boolean conversion
def str_to_bool(v):
    return True if str(v).lower() in ('yes', 'true', '1') else False

# Date conversion
def str_to_date(v):
    if not v:
        return None
    return datetime.strptime(v, "%Y-%m-%d").date()


#--------------- client section------------

@app.route("/get_client_rfi", methods=["GET"])
def get_client_rfi():
    try:

        conn = get_db_connection()
        with conn, conn.cursor() as cur:
            query = "SELECT * FROM rfi.rfi_records_client"
            cur.execute(query)

            rows = cur.fetchall()
            colnames = [desc[0] for desc in cur.description]
            results = [dict(zip(colnames, row)) for row in rows]
        print(results)
        return jsonify({"ok": True, "records": results}), 200

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500


@app.route("/send_client_response", methods=["POST"])
def send_client_response():
    try:
        payload = request.get_json(silent=True)
        rfi_reference = payload.get("rfi_reference") if payload else None


        document_list=payload.get("documents")

        conn = get_db_connection()
        for i in range(len(document_list)):
            info_cat=document_list[i]["InformationCategory"]
            infosub=document_list[i]["SubCategory"]
            b64=document_list[i]["imagebase64"]
            print(info_cat,infosub)

            query = """
                    INSERT INTO rfi.rfi_records_doc
                    (rfi_reference,information_category,information_subcategory,comments,imagebase64)
                    values
                    ('{ref_id}','{information_category}','{information_subcategory}','{comment}','{imagebase64}')
                """.format(ref_id=str(rfi_reference),
                           comment=str(payload.get("comment")),
                           information_category=str(info_cat),
                           information_subcategory=str(infosub),
                           imagebase64=str(b64)
                           )


            with conn, conn.cursor() as cur:
                cur.execute(query)

        conn.close()

        time.sleep(1)

        conn = get_db_connection()

        # 🔹 Query into DataFrame
        df = pd.read_sql("SELECT * FROM rfi.rfi_records_doc WHERE rfi_reference = '{ref_id}';".format(ref_id=str(rfi_reference)), conn)

        conn.close()

        if len(df)<1:
            return jsonify({"ok": False, "error": "rfi_reference is required"}), 400

        query = """
           INSERT INTO rfi.rfi_records
            SELECT rfi_reference,
                    rfi_type,
                    entity_type,
                    query_type,
                    email_subject,
                    information_requested_for,
                    sub_information,
                    sub_information_other,
                    details_comment,
                    information_requested_for_other
                    ,current_status
                    ,current_status_other
                    ,date_sent_to_support
                    ,date_sent_to_client
                    ,business_unit
                    ,business_unit_other
                    ,client_name
                    ,new_client_name
                    ,unique_id
                    ,risk_category
                    ,risk_category_details
                    ,country_incorporation
                    ,country_domicile
                    ,currencies
                    ,payment_type
                    ,banking_partners
                    ,counterparty_type
                    ,counterparties
                    ,case_owner
                    ,account_manager
                    ,case_handler
                    ,rfi_initiated_date
                    ,rfi_receiving_date
                    ,rfi_due_date
                    ,tat_days
            FROM rfi.rfi_records_client
            WHERE rfi_reference = '{ref_id}';
                """.format(ref_id=str(rfi_reference))

        conn = get_db_connection()
        with conn, conn.cursor() as cur:
            cur.execute(query)

        conn = get_db_connection()
        with conn, conn.cursor() as cur:
            query = "DELETE FROM rfi.rfi_records_client WHERE rfi_reference = %s ;"
            cur.execute(query, (rfi_reference,))

        return jsonify({"ok": True}), 201

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500




#------------------ Support API items---->

@app.route("/send_to_warning", methods=["POST"])
def warning_rfi():
    try:
        payload = request.get_json(silent=True)
        rfi_reference = payload.get("rfi_reference") if payload else None

        if not rfi_reference:
            return jsonify({"ok": False, "error": "rfi_reference is required"}), 400


        conn = get_db_connection()

        # 🔹 Query into DataFrame
        df = pd.read_sql("SELECT * FROM rfi.rfi_records_support WHERE rfi_reference = '{ref_id}';".format(ref_id=str(rfi_reference)), conn)

        conn.close()

        if len(df)<0:
            return jsonify({"ok": False, "error": "rfi_reference is required"}), 400

        query = """
                   INSERT INTO rfi.rfi_records_warning
                    SELECT *
                    FROM rfi.rfi_records_support
                    WHERE rfi_reference = '{ref_id}';
                """.format(ref_id=str(rfi_reference))

        conn = get_db_connection()
        with conn, conn.cursor() as cur:
            cur.execute(query)



        conn = get_db_connection()
        with conn, conn.cursor() as cur:
            query = "DELETE FROM rfi.rfi_records_support WHERE rfi_reference = %s ;"
            cur.execute(query, (rfi_reference,))



        return jsonify({"ok": True}), 201



    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500



@app.route("/send_to_reminder", methods=["POST"])
def reminder_rfi():
    try:
        payload = request.get_json(silent=True)
        rfi_reference = payload.get("rfi_reference") if payload else None

        if not rfi_reference:
            return jsonify({"ok": False, "error": "rfi_reference is required"}), 400


        conn = get_db_connection()

        # 🔹 Query into DataFrame
        df = pd.read_sql("SELECT * FROM rfi.rfi_records_support WHERE rfi_reference = '{ref_id}';".format(ref_id=str(rfi_reference)), conn)

        conn.close()

        if len(df)<0:
            return jsonify({"ok": False, "error": "rfi_reference is required"}), 400


        query = """
                   INSERT INTO rfi.rfi_records_reminder
                    SELECT *
                    FROM rfi.rfi_records_support
                    WHERE rfi_reference = '{ref_id}';
                """.format(ref_id=str(rfi_reference))

        conn = get_db_connection()
        with conn, conn.cursor() as cur:
            cur.execute(query)



        conn = get_db_connection()
        with conn, conn.cursor() as cur:
            query = "DELETE FROM rfi.rfi_records_support WHERE rfi_reference = %s ;"
            cur.execute(query, (rfi_reference,))


        return jsonify({"ok": True}), 201



    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500


@app.route("/send_to_client", methods=["POST"])
def client_rfi():
    try:
        payload = request.get_json(silent=True)
        rfi_reference = payload.get("rfi_reference") if payload else None
        rfi_comment = payload.get("rfi_reference")

        if not rfi_reference:
            return jsonify({"ok": False, "error": "rfi_reference is required"}), 400

        conn = get_db_connection()

        # 🔹 Query into DataFrame
        df = pd.read_sql("SELECT * FROM rfi.rfi_records_support WHERE rfi_reference = '{ref_id}';".format(ref_id=str(rfi_reference)), conn)

        conn.close()

        if len(df)<0:
            return jsonify({"ok": False, "error": "rfi_reference is required"}), 400

        # Always close connection



        query = """
                   INSERT INTO rfi.rfi_records_client
                    SELECT *
                    FROM rfi.rfi_records_support
                    WHERE rfi_reference = '{ref_id}';
                """.format(ref_id=str(rfi_reference))

        conn = get_db_connection()
        with conn, conn.cursor() as cur:
            cur.execute(query)
            # inserted = cur.fetchone()  # comes back as tuple


        conn = get_db_connection()
        with conn, conn.cursor() as cur:
            query = "DELETE FROM rfi.rfi_records_support WHERE rfi_reference = %s ;"
            cur.execute(query, (rfi_reference,))



        return jsonify({"ok": True}), 201



    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500





#--------------------- Queu APIs items

@app.route("/send_to_rejected", methods=["POST"])
def rejected_rfi():
    try:
        payload = request.get_json(silent=True)
        rfi_reference = payload.get("rfi_reference") if payload else None

        if not rfi_reference:
            return jsonify({"ok": False, "error": "rfi_reference is required"}), 400


        query = """
                   INSERT INTO rfi.rfi_records_rejected
                    SELECT *
                    FROM rfi.rfi_records
                    WHERE rfi_reference = '{ref_id}';
                """.format(ref_id=str(rfi_reference))

        conn = get_db_connection()
        with conn, conn.cursor() as cur:
            cur.execute(query)



        conn = get_db_connection()
        with conn, conn.cursor() as cur:
            query = "DELETE FROM rfi.rfi_records WHERE rfi_reference = %s ;"
            cur.execute(query, (rfi_reference,))



        return jsonify({"ok": True}), 201



    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500



@app.route("/send_to_accepted", methods=["POST"])
def accepted_rfi():
    try:
        payload = request.get_json(silent=True)
        rfi_reference = payload.get("rfi_reference") if payload else None

        if not rfi_reference:
            return jsonify({"ok": False, "error": "rfi_reference is required"}), 400


        query = """
                   INSERT INTO rfi.rfi_records_accepted
                    SELECT *
                    FROM rfi.rfi_records
                    WHERE rfi_reference = '{ref_id}';
                """.format(ref_id=str(rfi_reference))

        conn = get_db_connection()
        with conn, conn.cursor() as cur:
            cur.execute(query)



        conn = get_db_connection()
        with conn, conn.cursor() as cur:
            query = "DELETE FROM rfi.rfi_records WHERE rfi_reference = %s ;"
            cur.execute(query, (rfi_reference,))


        return jsonify({"ok": True}), 201



    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500


@app.route("/send_to_support", methods=["POST"])
def support_rfi():
    try:
        payload = request.get_json(silent=True)
        rfi_reference = payload.get("rfi_reference") if payload else None

        if not rfi_reference:
            return jsonify({"ok": False, "error": "rfi_reference is required"}), 400


        query = """
                   INSERT INTO rfi.rfi_records_support
                    SELECT *
                    FROM rfi.rfi_records
                    WHERE rfi_reference = '{ref_id}';
                """.format(ref_id=str(rfi_reference))

        conn = get_db_connection()
        with conn, conn.cursor() as cur:
            cur.execute(query)
            # inserted = cur.fetchone()  # comes back as tuple


        conn = get_db_connection()
        with conn, conn.cursor() as cur:
            query = "DELETE FROM rfi.rfi_records WHERE rfi_reference = %s ;"
            cur.execute(query, (rfi_reference,))



        return jsonify({"ok": True}), 201



    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500


@app.route("/add_rfi", methods=["POST"])
def add_rfi():
    try:
        payload = request.get_json(silent=True)
        print("Payload received:", payload)



        # 🟢 Map payload to DB fields
        data = {
            # Core Fields
            "rfi_reference": payload.get("rfi_reference"),
            "rfi_type": payload.get("rfi_type"),
            "entity_type": payload.get("entity_type"),
            "query_type": payload.get("query_type"),

            # Conditional Fields
            "email_subject": payload.get("email_subject"),
            "information_requested_for": payload.get("information_requested_for"),
            "sub_information": payload.get("sub_information"),
            "sub_information_other": payload.get("sub_information_other"),
            "details_comment": payload.get("details_comment"),
            "information_requested_for_other": payload.get("information_requested_for_other"),

            # Additional Fields
            "current_status": payload.get("current_status"),
            "current_status_other": payload.get("current_status_other"),
            "date_sent_to_support": payload.get("date_sent_to_support"),
            "date_sent_to_client": payload.get("date_sent_to_client"),
            "business_unit": payload.get("business_unit"),
            "business_unit_other": payload.get("business_unit_other"),

            # Client Details
            "client_name": payload.get("client_name"),
            "new_client_name": payload.get("new_client_name"),
            "unique_id": payload.get("unique_id"),
            "risk_category": payload.get("risk_category"),
            "risk_category_details": payload.get("risk_category_details"),
            "country_incorporation": payload.get("country_incorporation"),
            "country_domicile": payload.get("country_domicile"),

            # Extended Client Details
            "currencies": payload.get("currencies"),
            "payment_type": payload.get("payment_type"),
            "banking_partners": payload.get("banking_partners"),
            "counterparty_type": payload.get("counterparty_type"),
            "counterparties": payload.get("counterparties"),

            # User/Initiator Details
            "case_owner": payload.get("case_owner"),
            "account_manager": payload.get("account_manager"),
            "case_handler": payload.get("case_handler"),

            # Date Fields
            "rfi_initiated_date": payload.get("rfi_initiated_date"),
            "rfi_receiving_date": payload.get("rfi_receiving_date"),
            "rfi_due_date": payload.get("rfi_due_date"),
            "tat_days": payload.get("tat_days"),
        }

        print(data)
        print("-----------------------")

        # Build query
        columns = list(data.keys())
        column_names = ", ".join(columns)
        placeholders = ", ".join([f"%({c})s" for c in columns])

        query = f"""
            INSERT INTO rfi.rfi_records ({column_names})
            VALUES ({placeholders})
            RETURNING *;
        """

        conn = get_db_connection()
        with conn, conn.cursor() as cur:
            cur.execute(query, data)
            inserted = cur.fetchone()  # comes back as tuple

        return jsonify({"ok": True, "inserted": inserted}), 201

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route("/get_support_rfi", methods=["GET"])
def get_support_rfi():
    try:

        conn = get_db_connection()
        with conn, conn.cursor() as cur:
            query = "SELECT * FROM rfi.rfi_records_support"
            cur.execute(query)

            rows = cur.fetchall()
            colnames = [desc[0] for desc in cur.description]
            results = [dict(zip(colnames, row)) for row in rows]
        print(results)
        return jsonify({"ok": True, "records": results}), 200

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500



@app.route("/get_docs_rfi", methods=["POST"])
def get_docs_rfi():
    try:
        payload = request.get_json(silent=True)

        rfi_reference = payload.get("rfi_reference") if payload else None

        if not rfi_reference:
            return jsonify({"ok": False, "error": "rfi_reference is required"}), 400


        conn = get_db_connection()
        with conn, conn.cursor() as cur:
            query = "select * from rfi.rfi_records_doc where rfi_reference='{rfi}';".format(rfi=rfi_reference)
            cur.execute(query)

            rows = cur.fetchall()
            colnames = [desc[0] for desc in cur.description]
            results = [dict(zip(colnames, row)) for row in rows]

        return jsonify({"ok": True, "records": results}), 200

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500



@app.route("/get_rfi", methods=["GET"])
def get_rfi():
    try:
        rfi_reference = request.args.get("rfi_reference")  # Optional filter
        conn = get_db_connection()
        with conn, conn.cursor() as cur:
            query = "SELECT * FROM rfi.rfi_records"
            cur.execute(query, (rfi_reference,))

            rows = cur.fetchall()
            colnames = [desc[0] for desc in cur.description]
            results = [dict(zip(colnames, row)) for row in rows]
        print(results)
        return jsonify({"ok": True, "records": results}), 200

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500




# ✅ UPDATE USER
@app.route("/update_user", methods=["POST"])
def update_user():
    try:
        payload = request.get_json(silent=True)
        print(payload)
        email = payload.get("email")
        if not email:
            return jsonify({"ok": False, "error": "email is required"}), 400

        # Only update fields that are provided
        updatable_fields = ["email", "password", "secret_text", "role", "status", "first_name", "last_name"]
        set_clauses = []
        values = []

        for field in updatable_fields:
            if field in payload and payload.get(field) is not None:
                set_clauses.append(f"{field} = %s")
                values.append(payload.get(field))

        if not set_clauses:
            return jsonify({"ok": False, "error": "No fields to update"}), 400

        values.append(str(email))

        conn = get_db_connection()
        with conn, conn.cursor() as cur:
            query = f"""
                UPDATE stifle_db.public.users
                SET {", ".join(set_clauses)}
                WHERE email = %s
            """
            cur.execute(query, values)

        return jsonify({"ok": True, "updated": cur.rowcount}), 200

    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500


# ✅ DELETE USER
@app.route("/delete_user", methods=["POST"])
def delete_user():
    try:
        payload = request.get_json(silent=True)

        print(payload)
        email = payload.get("email")

        if not email:
            return jsonify({"ok": False, "error": "Provide user_id or email"}), 400

        conn = get_db_connection()
        with conn, conn.cursor() as cur:

            query = """
                DELETE FROM stifle_db.public.users
                WHERE email = %s
            """
            cur.execute(query, [str(email)])


        return jsonify({"ok": True, "deleted": cur.rowcount}), 200

    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route("/add_user", methods=["POST"])
def add_user():
    try:
        payload = request.get_json(silent=True)

        # rfi_reference = payload.get("rfi_reference") if payload else None

        user_id=uuid.uuid4()
        email=payload.get("email")
        password=payload.get("password")
        secret_text=payload.get("secret_text")
        role=payload.get("role")
        status=payload.get("status")
        first_name=payload.get("first_name")
        last_name = payload.get("last_name")

        conn = get_db_connection()
        with conn, conn.cursor() as cur:
            query = '''insert into stifle_db.public.users (
                    user_id,
                    email,
                    password,
                    secret_text,
                    role,
                    status,
                    first_name,
                    last_name
                ) values(
                '{user_id}',
                '{email}',
                '{password}',
                '{secret_text}',
                '{role}',
                '{status}',
                '{first_name}',
                '{last_name}'
                );'''.format(user_id=str(user_id),
                             email=str(email),
                             password=str(password),
                             secret_text=str(secret_text),
                             role=str(role),
                             status=str(status),
                             first_name=str(first_name),
                             last_name=str(last_name)
                             )
            cur.execute(query)
        return jsonify({"ok": True, "inserted": "created"}), 201

    except:
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route("/get_user_list", methods=["GET"])
def get_user_list():
    try:

        conn = get_db_connection()
        with conn, conn.cursor() as cur:
            query = '''SELECT user_id,
                            email,
                            role,
                            status,
                            first_name,
                            last_name
                        FROM stifle_db.public.users;'''
            cur.execute(query)

            rows = cur.fetchall()
            colnames = [desc[0] for desc in cur.description]
            results = [dict(zip(colnames, row)) for row in rows]
        print(results)
        return jsonify({"ok": True, "records": results}), 200

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500


# --- Login Endpoint ---
@app.route("/login", methods=["POST"])
def login():
    data = request.json
    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({"status": "failed", "message": "Email and password required"}), 400

    conn = get_db_connection()
    cur = conn.cursor()

    # Fetch user by email
    cur.execute("SELECT user_id, password,role FROM users WHERE email = %s", (email,))
    result = cur.fetchone()

    cur.close()
    conn.close()

    if not result:
        return jsonify({"status": "failed", "message": "Invalid email or password"}), 401

    user_id, stored_password, role = result

    # Compare plain text directly
    if password == stored_password:
        return jsonify({"status": "success", "user_id": str(user_id),"role":role}), 200
    else:
        return jsonify({"status": "failed", "message": "Invalid email or password"}), 401



@app.route('/get_country', methods=['GET'])
def get_country():
    if request.method == 'GET':
        try:
            temp_json=get_country_list()

            return temp_json

        except:
            temp_json={"countries":[]}

            return temp_json

    else:
        obj={
            "status":400,
            "description":"Only send POST request"
        }

        return obj


@app.route('/submit_rfi', methods=['POST'])
def submit_rfi():
    if request.method == 'POST':
        payload=request.get_json(silent=True)
        print(payload)
        data = {
            "id": payload["rfi_reference"],
            "client_name": payload["client_name"],
            "unique_id": payload["unique_id"],
            "risk_category": payload["risk_category"],
            "risk_category_details": payload["risk_category_details"],
            "entity_type": payload["entity_type"],
            "business_unit": payload["business_unit"],
            "rfi_type": payload["rfi_type"],
            "external_type": payload["external_type"],
            "rfi_receiving_date": str_to_date(payload["rfi_receiving_date"]),
            "rfi_initiated_date": str_to_date(payload["rfi_initiated_date"]),
            "rfi_due_date": str_to_date(payload["rfi_due_date"]),
            "rfi_sent_to_client": str_to_bool(payload["rfi_sent_to_client"]),
            "email_subject": payload["email_subject"],
            "information_requested": payload["information_requested"],
            "date_sent_to_support": str_to_date(payload["date_sent_to_support"]),
            "information_requested_for": payload["information_requested_for"],
            "information_requested_for_other": payload["information_requested_for_other"],
            "information_requested_by": payload["information_requested_by"],
            "date_sent_to_client": str_to_date(payload["date_sent_to_client"]),
            "client_response_received": str_to_bool(payload["client_response_received"]),
            "date_receiving_response": str_to_date(payload["date_receiving_response"]),
            "response_adequate": str_to_bool(payload["response_adequate"]),
            "missing_information": payload["missing_information"],
            "rfi_closure_date": str_to_date(payload["rfi_closure_date"]),
            "turn_around_time": payload["turn_around_time"],
            "current_status": payload["current_status"],
            "current_status_other": payload["current_status_other"],
            "action_plan": payload["action_plan"],
            "action_plan_other": payload["action_plan_other"],
            "case_owner": payload["case_owner"],
            "account_manager": payload["account_manager"],
            "case_handler": payload["case_handler"],
            "currencies": payload["currencies"],
            "currency_amounts": payload["currency_amounts"],
            "banking_partners": payload["banking_partners"],
            "banking_relationships": payload["banking_partner_relationships"],
            "counterparties": payload["counterparty_names"],
            "counterparty_details": payload["counterparty_details"]
        }

        # Connect to Postgres
        conn = psycopg2.connect(

            user="stifle",
            password="stifle+1234",
            host="78.46.87.50",
            port="5432",
            database="stifle_db"
        )
        cur = conn.cursor()

        # Create insert query dynamically
        columns = ', '.join(data.keys())
        placeholders = ', '.join(['%s'] * len(data))
        sql = f"INSERT INTO stifle_db.public.rfi_records ({columns}) VALUES ({placeholders})"

        cur.execute(sql, list(data.values()))
        conn.commit()

        cur.close()
        conn.close()

        print("Data inserted successfully!")
        return {
                    "status": "success",
                    "message": f"RFI record '{payload['rfi_reference']}' inserted successfully.",
                    "rfi_reference": payload["rfi_reference"]
                }
    else:
        return 'Only POST requests are allowed', 405



@app.route("/get_rfi_records", methods=["GET"])
def get_rfi_records():
    try:

        conn = psycopg2.connect(

            user="stifle",
            password="stifle+1234",
            host="78.46.87.50",
            port="5432",
            database="stifle_db"
        )

        cursor = conn.cursor()

        # Run query
        cursor.execute("SELECT * FROM public.rfi_records;")
        records = cursor.fetchall()
        colnames = [desc[0] for desc in cursor.description]

        # Convert to list of dicts
        data = [dict(zip(colnames, row)) for row in records]

        return jsonify(data), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()












if __name__ == '__main__':
    app.run(debug=True,host='0.0.0.0',port=5002)