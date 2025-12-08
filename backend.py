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

eastern = pytz.timezone('Europe/London')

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
#http://127.0.0.1:5002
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





#------new changes---->


@app.route("/add_rfi", methods=["POST"])
def add_rfi():
    try:
        payload = request.get_json(silent=True)
        print("Payload received:", payload)
        compliance_comments=payload.get("compliance_comments")
        compliance_comments=str(compliance_comments).replace("'","")
        compliance_comments = str(compliance_comments).replace("%", "")
        compliance_comments = str(compliance_comments).replace("`", "")


        # 🟢 Map payload to DB fields
        row = {
            "rfi_reference": payload.get("rfi_reference"),
            "rfi_type": payload.get("rfi_type"),
            "entity_type": payload.get("entity_type"),
            "query_types": payload.get("query_types"),
            "email_subject": payload.get("email_subject"),
            "business_unit": payload.get("business_unit"),
            "business_unit_other": payload.get("business_unit_other"),
            "client_name": payload.get("client_name"),
            "new_client_name": payload.get("new_client_name"),
            "unique_id": payload.get("unique_id"),
            "risk_category": payload.get("risk_category"),
            "risk_category_details": payload.get("risk_category_details"),
            "country_incorporation": payload.get("country_incorporation"),
            "country_domicile": payload.get("country_domicile"),
            "currencies": json.dumps(payload.get("currencies", [])),
            "payment_type": payload.get("payment_type"),
            "banking_partners": json.dumps(payload.get("banking_partners", [])),
            "counterparty_type": payload.get("counterparty_type"),
            "counterparties": json.dumps(payload.get("counterparties", [])),
            "case_owner": payload.get("case_owner"),
            "account_manager": payload.get("account_manager"),
            "case_handler": payload.get("case_handler"),
            "rfi_initiated_date": payload.get("rfi_initiated_date"),
            "rfi_receiving_date": payload.get("rfi_receiving_date"),
            "rfi_due_date": payload.get("rfi_due_date"),
            "tat_days": str(payload.get("tat_days")),
            "query_types_detailed": json.dumps(payload.get("query_types_detailed", [])),
            "current_status":         "initiated"
        }

        # Build INSERT that only touches the listed columns
        columns = list(row.keys())
        col_names = ", ".join(columns)
        # placeholders = ", ".join([f"({c})" for c in columns])

        temp_list=[]

        for each_key in row:
            insertion_item=row[each_key]
            insertion_item=str(insertion_item).replace("'","")
            insertion_item = str(insertion_item).replace("%", "")
            insertion_item = str(insertion_item).replace("`", "")

            temp_list.append("'{}'".format(insertion_item))
        placeholders=", ".join(temp_list)

        sql = '''delete from rfi.rfi_records
                    where rfi_reference=%s
                '''

        conn = get_db_connection()

        try:
            with conn, conn.cursor() as cur:
                cur.execute(sql, (
                    str(payload.get("rfi_reference")),

                ), )
        finally:
            conn.close()


        sql = f"INSERT INTO rfi.rfi_records ({col_names}) VALUES ({placeholders})"

        print(sql)

        conn = get_db_connection()


        try:
            with conn, conn.cursor() as cur:
                cur.execute(sql)
        finally:
            conn.close()


        sql = '''delete from rfi.rfi_records_compliance_comments
                    where rfi_reference=%s
                '''

        conn = get_db_connection()

        try:
            with conn, conn.cursor() as cur:
                cur.execute(sql, (
                    str(payload.get("rfi_reference")),

                ), )
        finally:
            conn.close()

        sql = '''INSERT INTO rfi.rfi_records_compliance_comments 
                (rfi_reference,comments) 
                VALUES ('{}','{}');'''.format(row["rfi_reference"],compliance_comments)

        print(sql)

        conn = get_db_connection()

        try:
            with conn, conn.cursor() as cur:
                cur.execute(sql)
        finally:
            conn.close()

        third_sql = '''delete from rfi.compliance_docs
                        where rfi_reference=%s
                                    '''

        conn = get_db_connection()

        try:
            with conn, conn.cursor() as cur:
                cur.execute(third_sql, (
                    str(payload.get("rfi_reference")),

                ), )
        finally:
            conn.close()



        third_sql = '''insert into rfi.compliance_docs
                                (rfi_reference,imagebase64)
                                values (%s, %s)
                            '''

        conn = get_db_connection()

        try:
            with conn, conn.cursor() as cur:
                cur.execute(third_sql, (
                    str(payload.get("rfi_reference")),
                    str(payload.get("uploaded_files")),
                ), )
        finally:
            conn.close()


        return jsonify({"status": "ok", "rfi_reference": row["rfi_reference"]}), 201

    except psycopg2.Error as db_err:
        # Database-level error
        print(traceback.format_exc())
        return jsonify({"status": "error", "type": "db_error", "message": str(db_err)}), 400
    except Exception as e:
        # Unexpected error
        print(traceback.format_exc())
        return jsonify({"status": "error", "type": "server_error", "message": str(e)}), 500


@app.route("/get_rfi_support", methods=["GET"])
def get_rfi_support():
    try:
        conn = get_db_connection()

        query = '''select log.*,
                        cc."comments" as compliance_comments,
                        rd."comments" as client_comments
                        from rfi.rfi_records log
                       left join rfi.rfi_records_compliance_comments cc
                            on cc.rfi_reference=log.rfi_reference 
                       left join rfi.rfi_records_doc rd
                        on rd.rfi_reference = log.rfi_reference 
                    where current_status in ('initiated','response submitted by client')
                '''
        df = pd.read_sql(query, conn)

        # Convert DataFrame to list of dicts
        results = df.to_dict(orient="records")

        print(results)
        return jsonify({"ok": True, "records": results}), 200

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500


#requests sent to clients, password of clients etc
@app.route("/add_support_action", methods=["POST"])
def add_support_action():
    try:
        payload = request.get_json(silent=True)
        
        row = {
            "rfi_reference": payload.get("rfi_reference"),
            "action": payload.get("action"),
            "current_status": payload.get("current_status"),
            "comments": payload.get("comments")
        }
        
        username = payload.get("username", "support_user")
        current_timestamp = datetime.now(eastern)
        
        # 🟢 ALWAYS save support comment to history table
        if row["comments"] and row["comments"].strip():
            print(f"💾 Saving SUPPORT comment to history for RFI: {row['rfi_reference']}")
            
            conn = get_db_connection()
            try:
                with conn.cursor() as cur:
                    cur.execute("""
                        INSERT INTO rfi.rfi_comments_history 
                        (rfi_reference, comment_type, comment_text, comment_date, created_by)
                        VALUES (%s, %s, %s, %s, %s)
                        RETURNING id
                    """, (
                        str(row["rfi_reference"]),
                        'support',  # comment_type = support
                        str(row["comments"]),
                        current_timestamp,
                        str(username)
                    ))
                    
                    comment_id = cur.fetchone()[0]
                    conn.commit()
                    print(f"✅ Support comment saved to history! ID: {comment_id}")
                    
            except Exception as e:
                print(f"❌ Failed to save support comment to history: {e}")
                conn.rollback()
            finally:
                conn.close()

        if row["current_status"]=="initiated":


            query1='''delete from  rfi.rfi_records_comments
                        where rfi_reference='{}';
                        '''.format(row["rfi_reference"])
            conn = get_db_connection()

            try:
                with conn, conn.cursor() as cur:
                    cur.execute(query1)
            finally:
                conn.close()

            # Build INSERT that only touches the listed columns
            columns = list(row.keys())
            col_names = ", ".join(columns)
            # placeholders = ", ".join([f"({c})" for c in columns])

            temp_list=[]

            row["current_status"]=row["action"]


            for each_key in row:
                temp_list.append("'{}'".format(row[each_key]))
            placeholders=", ".join(temp_list)

            sql = f"INSERT INTO rfi.rfi_records_comments ({col_names}) VALUES ({placeholders})"

            print(sql)

            conn = get_db_connection()


            try:
                with conn, conn.cursor() as cur:
                    cur.execute(sql)
            finally:
                conn.close()

            if row["action"]=='accept':
                second_sql = '''update rfi.rfi_records
                                    set current_status='send-back-to-compliance'
                                    where rfi_reference='{rfi_reference}';
                                    '''.format( rfi_reference=row["rfi_reference"])

                conn = get_db_connection()

                try:
                    with conn, conn.cursor() as cur:
                        cur.execute(second_sql)
                finally:
                    conn.close()
            elif row["action"]=='reject':
                second_sql='''update rfi.rfi_records
                        set current_status='send-to-client'
                        where rfi_reference='{rfi_reference}';
                        '''.format(rfi_reference=row["rfi_reference"])

                conn = get_db_connection()

                try:
                    with conn, conn.cursor() as cur:
                        cur.execute(second_sql)
                finally:
                    conn.close()
                print(row["action"])

            if row["action"]=="send-to-client":

                second_sql = '''update rfi.rfi_records
                                    set current_status='{action}'
                                    where rfi_reference='{rfi_reference}';
                                    '''.format(action=row["action"], rfi_reference=row["rfi_reference"])

                conn = get_db_connection()

                try:
                    with conn, conn.cursor() as cur:
                        cur.execute(second_sql)
                finally:
                    conn.close()
                print(row["action"])


                conn = get_db_connection()

                # 🔹 Query into DataFrame
                df = pd.read_sql("SELECT client_name FROM rfi.rfi_records WHERE rfi_reference = '{ref_id}';".format(ref_id=str(row["rfi_reference"])), conn)
                conn.close()

                print(df)
                client_name=df["client_name"][0]
                username='''{client_name}'''.format(client_name=client_name)
                password='''client_123'''.format(client_name)

                third_sql = '''
                            delete from rfi.client_login 
                            where rfi_reference=%s and username=%s
                            '''

                conn = get_db_connection()

                try:
                    with conn, conn.cursor() as cur:
                        cur.execute(third_sql,(row["rfi_reference"],username,))

                finally:
                    conn.close()


                third_sql='''
                INSERT INTO rfi.client_login (rfi_reference,client_name,username,password) 
                Values ('{}','{}','{}','{}')
                '''.format(row["rfi_reference"],client_name,username,password)

                conn = get_db_connection()

                try:
                    with conn, conn.cursor() as cur:
                        cur.execute(third_sql)
                finally:
                    conn.close()


            return jsonify({"status": "ok", "rfi_reference": row["rfi_reference"]}), 201

        else:

            query1 = '''delete from  rfi.rfi_records_comments
                                    where rfi_reference='{}';
                                    '''.format(row["rfi_reference"])
            conn = get_db_connection()

            try:
                with conn, conn.cursor() as cur:
                    cur.execute(query1)
            finally:
                conn.close()

            # Build INSERT that only touches the listed columns
            columns = list(row.keys())
            col_names = ", ".join(columns)
            # placeholders = ", ".join([f"({c})" for c in columns])

            temp_list = []

            row["current_status"] = row["action"]

            for each_key in row:
                temp_list.append("'{}'".format(row[each_key]))
            placeholders = ", ".join(temp_list)

            sql = f"INSERT INTO rfi.rfi_records_comments ({col_names}) VALUES ({placeholders})"

            print(sql)

            conn = get_db_connection()

            try:
                with conn, conn.cursor() as cur:
                    cur.execute(sql)
            finally:
                conn.close()

            if row["action"] == 'accept':
                second_sql = '''update rfi.rfi_records
                                    set current_status='send-back-to-compliance'
                                    where rfi_reference='{rfi_reference}';
                                    '''.format(rfi_reference=row["rfi_reference"])

                conn = get_db_connection()

                try:
                    with conn, conn.cursor() as cur:
                        cur.execute(second_sql)
                finally:
                    conn.close()
            elif row["action"] == 'reject':
                second_sql = '''update rfi.rfi_records
                        set current_status='send-to-client'
                        where rfi_reference='{rfi_reference}';
                        '''.format(rfi_reference=row["rfi_reference"])

                conn = get_db_connection()

                try:
                    with conn, conn.cursor() as cur:
                        cur.execute(second_sql)
                finally:
                    conn.close()
                print(row["action"])

            return jsonify({"status": "ok", "rfi_reference": row["rfi_reference"]}), 201



    except psycopg2.Error as db_err:
        # Database-level error
        print(traceback.format_exc())
        return jsonify({"status": "error", "type": "db_error", "message": str(db_err)}), 400
    except Exception as e:
        # Unexpected error
        print(traceback.format_exc())
        return jsonify({"status": "error", "type": "server_error", "message": str(e)}), 500



#requests sent to clients, password of clients etc
@app.route("/add_case_manager_action", methods=["POST"])
def add_case_manager_action():
    try:
        payload = request.get_json(silent=True)
        print("Payload received:", payload)

        # 🟢 Map payload to DB fields
        row = {
            "rfi_reference": payload.get("reference_number"),
            "action":payload.get("action"),

        }

        if row["action"]=="Send back to Support":



            second_sql='''update rfi.rfi_records
                    set current_status='initiated'
                    where rfi_reference='{rfi_reference}';
                    '''.format(rfi_reference=row["rfi_reference"])

            conn = get_db_connection()

            try:
                with conn, conn.cursor() as cur:
                    cur.execute(second_sql)
            finally:
                conn.close()
            print(row["action"])



            return jsonify({"status": "ok", "rfi_reference": row["rfi_reference"]}), 201

        else:

            second_sql = '''update rfi.rfi_records
                                set current_status='{action}'
                                where rfi_reference='{rfi_reference}';
                                '''.format(action=row["action"], rfi_reference=row["rfi_reference"])

            conn = get_db_connection()

            try:
                with conn, conn.cursor() as cur:
                    cur.execute(second_sql)
            finally:
                conn.close()

            return jsonify({"status": "ok", "rfi_reference": row["rfi_reference"]}), 201



    except psycopg2.Error as db_err:
        # Database-level error
        print(traceback.format_exc())
        return jsonify({"status": "error", "type": "db_error", "message": str(db_err)}), 400
    except Exception as e:
        # Unexpected error
        print(traceback.format_exc())
        return jsonify({"status": "error", "type": "server_error", "message": str(e)}), 500




@app.route("/client_login", methods=["POST"])
def client_login():
    try:
        payload = request.get_json(silent=True)
        print("Payload received:", payload)


        # 🟢 Map payload to DB fields
        row = {
            "username" : payload.get("username"),
            "password" : payload.get("password")
        }

        conn = get_db_connection()

        query='''select * from rfi.client_login
                where username='{}' and password='{}';'''.format(row["username"],row["password"])

        # 🔹 Query into DataFrame
        df = pd.read_sql(query, conn)
        conn.close()

        if len(df)<1:
            return jsonify({"status": "failed", "message": "Email and password required"}), 400
        else:
            return jsonify({"status": "success", "username": str(row["username"])}), 200

    except Exception as e:
        # Unexpected error
        print(traceback.format_exc())
        return jsonify({"status": "error", "type": "server_error", "message": str(e)}), 500

@app.route("/fetch_client_rfi", methods=["POST"])
def fetch_client_rfi():
    try:
        payload = request.get_json(silent=True)
        print("Payload received:", payload)


        # 🟢 Map payload to DB fields
        row = {
            "username" : payload.get("username")
        }

        conn = get_db_connection()
        with conn, conn.cursor() as cur:
            query='''
                select 
                    rr.rfi_reference,
                    rr.query_types,
                    rr.email_subject ,
                    rr.client_name ,
                    rr.risk_category ,
                    rr.currencies ,
                    rr.banking_partners ,
                    rr.counterparties ,
                    rr.case_owner ,
                    rr.account_manager,
                    rr.query_types_detailed ,
                    rr.rfi_due_date ,
                    rrc."comments" ,
                    cc."comments" as compliance_comments
                from rfi.client_login log
                left join rfi.rfi_records rr
                on rr.rfi_reference = log.rfi_reference
                left join rfi.rfi_records_comments rrc 
                on rrc.rfi_reference =log.rfi_reference
                left join rfi.rfi_records_compliance_comments cc
                on cc.rfi_reference=log.rfi_reference 
                where username='{}'
                  and rr.current_status ='send-to-client'
                ;
                 '''.format(row["username"])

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
        current_date = datetime.now(eastern).date()
        current_timestamp = datetime.now(eastern)
        print(current_date)

        payload = request.get_json(silent=True)
        rfi_reference = payload.get("rfi_reference") if payload else None
        document_list = payload.get("documents")
        client_comment = payload.get("comment", "")
        
        username = request.headers.get('X-Username') or payload.get('username') or 'client'

        conn = get_db_connection()
        
        # ============ CRITICAL FIX: SAVE COMMENT WITH COMMIT ============
        if client_comment and client_comment.strip():  # Use strip() to check for empty strings
            print(f"💾 Saving comment to history for RFI: {rfi_reference}")
            
            history_query = """
                INSERT INTO rfi.rfi_comments_history 
                (rfi_reference, comment_type, comment_text, comment_date, created_by)
                VALUES (%s, %s, %s, %s, %s)
            """
            
            try:
                with conn, conn.cursor() as cur:
                    cur.execute(history_query, (
                        str(rfi_reference),
                        'client',
                        str(client_comment),
                        current_timestamp,
                        str(username)
                    ))
                conn.commit()  # ← THIS IS CRITICAL!
                print(f"✅ Comment saved to history table")
            except Exception as e:
                print(f"❌ Failed to save comment: {e}")
                conn.rollback()  # Rollback if error
        else:
            print("⚠️  No comment to save (empty or None)")

        # 2. Delete existing documents (original code)
        query = """
            DELETE from rfi.rfi_records_doc
            where rfi_reference=%s
        """

        with conn, conn.cursor() as cur:
            cur.execute(query, (str(rfi_reference),))
        conn.commit()  # ← Commit the delete

        conn.close()
        time.sleep(1)

        # 3. Insert new documents (original code)
        conn = get_db_connection()
        for i in range(len(document_list)):
            info_cat = document_list[i]["InformationCategory"]
            infosub = document_list[i]["SubCategory"]
            b64 = document_list[i]["imagebase64"]
            print(info_cat, infosub)

            query = """
                INSERT INTO rfi.rfi_records_doc
                (rfi_reference, information_category, information_subcategory, comments, imagebase64)
                VALUES (%s, %s, %s, %s, %s)
            """

            with conn, conn.cursor() as cur:
                cur.execute(query,(
                    str(rfi_reference),
                    str(info_cat),
                    str(infosub),
                    str(client_comment),
                    str(b64),
                ))
            conn.commit()  # ← Commit each document insert

        conn.close()
        time.sleep(1)

        # 4. Update RFI status (original code)
        second_sql = '''update rfi.rfi_records
                        set current_status='{action}'
                        where rfi_reference='{rfi_reference}';
                        '''.format(action="response submitted by client", rfi_reference=rfi_reference)

        conn = get_db_connection()
        try:
            with conn, conn.cursor() as cur:
                cur.execute(second_sql)
            conn.commit()  # ← Commit
        finally:
            conn.close()

        time.sleep(1)

        # 5. Clear and update client response log (original code)
        conn = get_db_connection()
        query = """
            DELETE from rfi.clientresponse_log
            where rfi_reference=%s
        """

        with conn, conn.cursor() as cur:
            cur.execute(query, (str(rfi_reference),))
        conn.commit()  # ← Commit
        conn.close()
        time.sleep(1)

        third_sql = '''insert into rfi.clientresponse_log
                        (rfi_reference, client_response_date)
                        values (%s, %s)
                    '''

        conn = get_db_connection()
        try:
            with conn, conn.cursor() as cur:
                cur.execute(third_sql, (
                    str(rfi_reference),
                    str(current_date),
                ))
            conn.commit()  # ← Commit
        finally:
            conn.close()

        return jsonify({"ok": True}), 201

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500
    
@app.route("/get_comments_history/<rfi_reference>", methods=["GET"])
def get_comments_history(rfi_reference):
    """Get all comments history for an RFI"""
    try:
        conn = get_db_connection()
        
        query = """
            SELECT id, rfi_reference, comment_type, comment_text, 
                   comment_date, created_by
            FROM rfi.rfi_comments_history
            WHERE rfi_reference = %s
            ORDER BY comment_date DESC
        """
        
        with conn, conn.cursor() as cur:
            cur.execute(query, (str(rfi_reference),))
            results = cur.fetchall()
        
        conn.close()
        
        # Convert to list of dicts
        comments = []
        for row in results:
            comments.append({
                "id": row[0],
                "rfi_reference": row[1],
                "comment_type": row[2],
                "comment_text": row[3],
                "comment_date": row[4].isoformat() if row[4] else None,
                "created_by": row[5]
            })
        
        return jsonify({"ok": True, "comments": comments}), 200
        
    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500


@app.route("/get_compliance_docs", methods=["POST"])
def get_compliance_docs():
    try:

        current_date = datetime.now(eastern).date()

        print(current_date)

        payload = request.get_json(silent=True)
        print(payload)
        rfi_reference = payload.get("rfi_reference") if payload else None


        conn = get_db_connection()


        query = """
                select * from rfi.compliance_docs
                where rfi_reference=%s
                    """

        read_sql=pandas.read_sql(query,conn, params=(rfi_reference,))

        print(read_sql)

        with conn, conn.cursor() as cur:
            cur.execute(query, (
                str(rfi_reference),
            ), )



            rows = cur.fetchall()
            colnames = [desc[0] for desc in cur.description]
            results = [dict(zip(colnames, row)) for row in rows]
        print(results)
        return jsonify({"ok": True, "records": results}), 200

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500




#--------------- Admin edits-------


@app.route("/get_case_owner", methods=["GET"])
def get_case_owner():
    try:
        conn = get_db_connection()

        query = '''select * from rfi.case_owners
                '''
        df = pd.read_sql(query, conn)

        # Convert DataFrame to list of dicts
        results = df.to_dict(orient="records")

        print(results)
        return jsonify({"ok": True, "records": results}), 200

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route("/get_account_manager", methods=["GET"])
def get_account_manager():
    try:
        conn = get_db_connection()

        query = '''select * from rfi.account_manager
                '''
        df = pd.read_sql(query, conn)

        # Convert DataFrame to list of dicts
        results = df.to_dict(orient="records")

        print(results)
        return jsonify({"ok": True, "records": results}), 200

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route("/get_case_handler", methods=["GET"])
def get_case_handler():
    try:
        conn = get_db_connection()

        query = '''select * from rfi.case_handler
                '''
        df = pd.read_sql(query, conn)

        # Convert DataFrame to list of dicts
        results = df.to_dict(orient="records")

        print(results)
        return jsonify({"ok": True, "records": results}), 200

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route("/get_currencies", methods=["GET"])
def get_currencies():
    try:
        conn = get_db_connection()

        query = '''select * from rfi.currencies
                '''
        df = pd.read_sql(query, conn)

        # Convert DataFrame to list of dicts
        results = df.to_dict(orient="records")

        return jsonify({"ok": True, "records": results}), 200

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route("/get_banking_partners", methods=["GET"])
def get_banking_partners():
    try:
        conn = get_db_connection()

        query = '''select * from stifle_db.public.banking_partners;
                '''
        df = pd.read_sql(query, conn)

        # Convert DataFrame to list of dicts
        results = df.to_dict(orient="records")

        return jsonify({"ok": True, "records": results}), 200

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route("/get_client_details", methods=["GET"])
def get_client_details():
    try:
        conn = get_db_connection()

        query = '''select * from stifle_db.rfi.client_details;
                '''
        df = pd.read_sql(query, conn)

        # Convert DataFrame to list of dicts
        results = df.to_dict(orient="records")

        return jsonify({"ok": True, "records": results}), 200

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500


@app.route("/add_client_details", methods=["POST"])
def add_client_details():
    try:
        payload = request.get_json(silent=True)
        print(payload)

        conn = get_db_connection()

        query = """
            INSERT INTO rfi.client_details
            (
                client_name,
                client_email,
                client_phone
            )
            VALUES (%s, %s, %s)
        """

        try:
            with conn, conn.cursor() as cur:
                cur.execute(query, (
                    payload.get("name"),
                    payload.get("email"),
                    payload.get("phone")
                ))
        finally:
            conn.close()

        return jsonify({"ok": True}), 201

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500


@app.route("/add_country", methods=["POST"])
def add_country():
    try:
        payload = request.get_json(silent=True)
        print(payload)
        row = {
            "Country": payload.get("Country"),

        }

        time.sleep(1)

        sql = '''insert into stifle_db.public.countries
                        (country_name)
                        Values
                        ('{}')
                        '''.format(row["Country"])

        conn = get_db_connection()

        try:
            with conn, conn.cursor() as cur:
                cur.execute(sql)
        finally:
            conn.close()


        return jsonify({"ok": True}), 201

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route("/add_banking_partners", methods=["POST"])
def add_banking_partners():
    try:
        payload = request.get_json(silent=True)
        print(payload)
        row = {
            "code": payload.get("Code"),
            "Name": payload.get("Name"),

        }

        time.sleep(1)

        sql = '''insert into stifle_db.public.banking_partners
                        (code, name)
                        Values
                        ('{}','{}')
                        '''.format(row["code"],row["Name"])

        conn = get_db_connection()

        try:
            with conn, conn.cursor() as cur:
                cur.execute(sql)
        finally:
            conn.close()


        return jsonify({"ok": True}), 201

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500


@app.route("/add_currency", methods=["POST"])
def add_currency():
    try:
        payload = request.get_json(silent=True)
        print(payload)
        row = {
            "code": payload.get("Code"),
            "currency": payload.get("Name"),

        }

        time.sleep(1)

        sql = '''insert into rfi.currencies
                        (code, currency)
                        Values
                        ('{}','{}')
                        '''.format(row["code"],row["currency"])

        conn = get_db_connection()

        try:
            with conn, conn.cursor() as cur:
                cur.execute(sql)
        finally:
            conn.close()


        return jsonify({"ok": True}), 201

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500


@app.route("/add_case_owner", methods=["POST"])
def add_case_owner():
    try:
        payload = request.get_json(silent=True)
        row = {
            "Name": payload.get("Name"),
            "Email": payload.get("Email"),
            "Status": payload.get("Status"),
        }

        time.sleep(1)

        sql = '''insert into rfi.case_owners
                        (Name,Email,Status)
                        Values
                        ('{}','{}','{}')
                        '''.format(row["Name"],row["Email"],row["Status"])

        conn = get_db_connection()

        try:
            with conn, conn.cursor() as cur:
                cur.execute(sql)
        finally:
            conn.close()


        return jsonify({"ok": True}), 201

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route("/add_account_manager", methods=["POST"])
def add_account_manager():
    try:
        payload = request.get_json(silent=True)
        row = {
            "Name": payload.get("Name"),
            "Email": payload.get("Email"),
            "Status": payload.get("Status"),
        }

        time.sleep(1)

        sql = '''insert into rfi.account_manager
                        (Name,Email,Status)
                        Values
                        ('{}','{}','{}')
                        '''.format(row["Name"],row["Email"],row["Status"])

        conn = get_db_connection()

        try:
            with conn, conn.cursor() as cur:
                cur.execute(sql)
        finally:
            conn.close()


        return jsonify({"ok": True}), 201

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route("/add_case_handler", methods=["POST"])
def add_case_handler():
    try:
        payload = request.get_json(silent=True)
        row = {
            "Name": payload.get("Name"),
            "Email": payload.get("Email"),
            "Status": payload.get("Status"),
        }

        time.sleep(1)

        sql = '''insert into rfi.case_handler
                        (Name,Email,Status)
                        Values
                        ('{}','{}','{}')
                        '''.format(row["Name"],row["Email"],row["Status"])

        conn = get_db_connection()

        try:
            with conn, conn.cursor() as cur:
                cur.execute(sql)
        finally:
            conn.close()


        return jsonify({"ok": True}), 201

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500



@app.route("/update_client_details", methods=["POST"])
def update_client_details():
    try:
        payload = request.get_json(silent=True)
        print(payload)

        conn = get_db_connection()

        query = """
            UPDATE rfi.client_details
            SET 
                client_name = %s,
                client_email = %s,
                client_phone = %s
            WHERE client_id = %s
        """

        try:
            with conn, conn.cursor() as cur:
                cur.execute(query, (
                    payload.get("name"),
                    payload.get("email"),
                    payload.get("phone"),
                    payload.get("client_id")
                ))
        finally:
            conn.close()

        return jsonify({"ok": True}), 201

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500


@app.route("/update_currency", methods=["POST"])
def update_currency():
    try:
        payload = request.get_json(silent=True)
        row = {
            "code": payload.get("Code"),
            "currency": payload.get("Name"),

        }

        time.sleep(1)

        sql = '''update rfi.currencies
                  Set currency='{currency}'
                   where code='{code}'
                        '''.format(currency=row["currency"],code=row["code"])

        conn = get_db_connection()

        try:
            with conn, conn.cursor() as cur:
                cur.execute(sql)
        finally:
            conn.close()


        return jsonify({"ok": True}), 201

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route("/update_case_owner", methods=["POST"])
def update_case_owner():
    try:
        payload = request.get_json(silent=True)
        row = {
            "Name": payload.get("Name"),
            "Email": payload.get("Email"),
            "Status": payload.get("Status"),
        }

        time.sleep(1)

        sql = '''update rfi.case_owners
                  Set Name='{Name}', Email='{Email}', Status='{Status}'
                   where Email='{Email}'
                        '''.format(Name=row["Name"],Email=row["Email"],Status=row["Status"])

        conn = get_db_connection()

        try:
            with conn, conn.cursor() as cur:
                cur.execute(sql)
        finally:
            conn.close()


        return jsonify({"ok": True}), 201

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route("/update_account_manager", methods=["POST"])
def update_account_manager():
    try:
        payload = request.get_json(silent=True)
        row = {
            "Name": payload.get("Name"),
            "Email": payload.get("Email"),
            "Status": payload.get("Status"),
        }

        time.sleep(1)

        sql = '''update rfi.account_manager
                  Set Name='{Name}' , Email='{Email}' , Status='{Status}'
                   where Email='{Email}'
                        '''.format(Name=row["Name"],Email=row["Email"],Status=row["Status"])

        conn = get_db_connection()

        try:
            with conn, conn.cursor() as cur:
                cur.execute(sql)
        finally:
            conn.close()


        return jsonify({"ok": True}), 201

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route("/update_case_handler", methods=["POST"])
def update_case_handler():
    try:
        payload = request.get_json(silent=True)
        row = {
            "Name": payload.get("Name"),
            "Email": payload.get("Email"),
            "Status": payload.get("Status"),
        }

        time.sleep(1)

        sql = '''update into rfi.case_handler
                  Set Name='{Name}' , Email='{Email}' , Status='{Status}'
                   where Email='{Email}'
                        '''.format(Name=row["Name"],Email=row["Email"],Status=row["Status"])

        conn = get_db_connection()

        try:
            with conn, conn.cursor() as cur:
                cur.execute(sql)
        finally:
            conn.close()


        return jsonify({"ok": True}), 201

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500


@app.route("/delete_client_details", methods=["POST"])
def delete_client_details():
    try:
        payload = request.get_json(silent=True)
        print(payload)

        conn = get_db_connection()

        query = """
            DELETE FROM rfi.client_details
            WHERE client_id = %s
        """

        try:
            with conn, conn.cursor() as cur:
                cur.execute(query, (
                    payload.get("id"),
                ))
        finally:
            conn.close()

        return jsonify({"ok": True}), 201

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route("/delete_case_owner", methods=["POST"])
def delete_case_owner():
    try:
        payload = request.get_json(silent=True)
        row = {
            "Name": payload.get("Name"),
            "Email": payload.get("Email"),
            "Status": payload.get("Status"),
        }

        time.sleep(1)

        sql = '''Delete from rfi.case_owners
                   where Email='{Email}'
                        '''.format(Name=row["Name"],Email=row["Email"],Status=row["Status"])

        conn = get_db_connection()

        try:
            with conn, conn.cursor() as cur:
                cur.execute(sql)
        finally:
            conn.close()


        return jsonify({"ok": True}), 201

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route("/delete_account_manager", methods=["POST"])
def delete_account_manager():
    try:
        payload = request.get_json(silent=True)
        row = {
            "Name": payload.get("Name"),
            "Email": payload.get("Email"),
            "Status": payload.get("Status"),
        }

        time.sleep(1)

        sql = '''Delete from rfi.account_manager
                   where Email='{Email}'
                        '''.format(Name=row["Name"],Email=row["Email"],Status=row["Status"])

        conn = get_db_connection()

        try:
            with conn, conn.cursor() as cur:
                cur.execute(sql)
        finally:
            conn.close()


        return jsonify({"ok": True}), 201

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route("/delete_case_handler", methods=["POST"])
def delete_case_handler():
    try:
        payload = request.get_json(silent=True)
        row = {
            "Name": payload.get("Name"),
            "Email": payload.get("Email"),
            "Status": payload.get("Status"),
        }

        time.sleep(1)

        sql = '''Delete from rfi.case_handler
                   where Email='{Email}'
                        '''.format(Name=row["Name"],Email=row["Email"],Status=row["Status"])

        conn = get_db_connection()

        try:
            with conn, conn.cursor() as cur:
                cur.execute(sql)
        finally:
            conn.close()


        return jsonify({"ok": True}), 201

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route("/delete_currency", methods=["POST"])
def delete_currency():
    try:
        payload = request.get_json(silent=True)
        row = {
            "code": payload.get("Code"),
            "currency": payload.get("Name"),

        }
        time.sleep(1)

        sql = '''Delete from rfi.currencies
                   where code='{code}'
                        '''.format(code=row["code"])

        conn = get_db_connection()

        try:
            with conn, conn.cursor() as cur:
                cur.execute(sql)
        finally:
            conn.close()


        return jsonify({"ok": True}), 201

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route("/delete_country", methods=["POST"])
def delete_country():
    try:
        payload = request.get_json(silent=True)
        row = {
            "Country": payload.get("Country"),

        }
        time.sleep(1)

        sql = '''Delete from stifle_db.public.countries
                   where country_name='{Country}'
                        '''.format(Country=row["Country"])

        conn = get_db_connection()

        try:
            with conn, conn.cursor() as cur:
                cur.execute(sql)
        finally:
            conn.close()


        return jsonify({"ok": True}), 201

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route("/delete_banking_partners", methods=["POST"])
def delete_banking_partners():
    try:
        payload = request.get_json(silent=True)
        row = {
            "code": payload.get("Code"),
            "bank": payload.get("Name"),

        }
        time.sleep(1)

        sql = '''Delete from stifle_db.public.banking_partners
                   where code='{code}'
                        '''.format(code=row["code"])

        conn = get_db_connection()

        try:
            with conn, conn.cursor() as cur:
                cur.execute(sql)
        finally:
            conn.close()


        return jsonify({"ok": True}), 201

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500



@app.route("/delete_rfi", methods=["POST"])
def delete_rfi():
    try:
        payload = request.get_json(silent=True)
        print(payload)
        row = {
            "rfi_reference": payload.get("rfi_reference")
        }

        time.sleep(1)

        sql = '''Delete from rfi.rfi_records
                   where rfi_reference='{rfi_reference}'
                        '''.format(rfi_reference=row["rfi_reference"])

        conn = get_db_connection()

        try:
            with conn, conn.cursor() as cur:
                cur.execute(sql)
        finally:
            conn.close()


        return jsonify({"ok": True}), 201

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500



@app.route("/get_docs_rfi", methods=["POST"])
def get_docs_rfi():
    try:
        payload = request.get_json(silent=True)
        print(payload)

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


@app.route("/get_client_response", methods=["POST"])
def get_client_response():
    try:
        payload = request.get_json(silent=True)
        print("get_client_response--------------------->\n")
        print(payload)
        username = payload.get("username") if payload else None

        if not username:
            return jsonify({"ok": False, "error": "rfi_reference is required"}), 400


        conn = get_db_connection()
        with conn, conn.cursor() as cur:
            query = '''select rd.*
                            from 
                            rfi.rfi_records_doc rd
                            inner join rfi.rfi_records log
                                on rd.rfi_reference =log.rfi_reference
                            left join rfi.client_login login
	                            on login.rfi_reference=log.rfi_reference  
                            where log.current_status= 'response submitted by client'
                            and login.username='{}';'''.format(username)
            cur.execute(query)

            rows = cur.fetchall()
            colnames = [desc[0] for desc in cur.description]
            results = [dict(zip(colnames, row)) for row in rows]
        print(results)
        return jsonify({"ok": True, "records": results}), 200

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500


#---------------------new changes end------->




@app.route("/get_rfi", methods=["GET"])
def get_rfi():
    try:
        conn = get_db_connection()

        query = '''select 
            log.rfi_reference,
            log.rfi_type,
            log.entity_type,
            log.query_types,
            log.email_subject,
            log.business_unit,
            log.business_unit_other,
            log.client_name,
            log.new_client_name,
            log.unique_id,
            log.risk_category,
            log.risk_category_details,
            log.country_incorporation,
            log.country_domicile,
            log.currencies,
            log.payment_type,
            log.banking_partners,
            log.counterparty_type,
            log.counterparties,
            log.case_owner,
            log.account_manager,
            log.case_handler,
            log.rfi_initiated_date,
            log.rfi_receiving_date,
            log.rfi_due_date,
            log.tat_days,
            log.current_status,
            log.created_at,
           cc."comments" as compliance_comments,
           rd."comments" as client_comments,
            sc."comments" as support_comments,
            coalesce((TO_DATE(NULLIF(clrfi.client_response_date, ''), 'YYYY-MM-DD') - TO_DATE(NULLIF(rfi_due_date, ''), 'YYYY-MM-DD')),0) AS TAT_Breach
           from rfi.rfi_records log
           left join rfi.rfi_records_compliance_comments cc
           	on cc.rfi_reference=log.rfi_reference 
           left join rfi.rfi_records_doc rd
             on rd.rfi_reference = log.rfi_reference
           left join  rfi.rfi_records_comments sc
           	on sc.rfi_reference =log.rfi_reference 
            left join rfi.clientresponse_log clrfi
            on clrfi.rfi_reference=log.rfi_reference;
                        '''
        df = pd.read_sql(query, conn)

        # Convert DataFrame to list of dicts
        results = df.to_dict(orient="records")

        print(results)
        return jsonify({"ok": True, "records": results}), 200

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500

 
@app.route("/get_rfi_filters", methods=["POST"])
def get_rfi_filters():
    payload = request.get_json(silent=True)
    print(payload)

    params=[]
    filters=""

    '''log.entity_type=%s and log.risk_category=%s and log.current_status=%s
                and log.case_owner=%s and log.rfi_initiated_date between %s and %s '''

    entity_type =  payload.get("entity_type")
    if entity_type!=None:
        params.append(entity_type)
        filters+=" log.entity_type=%s and"

    risk_category = payload.get("risk_category")
    if risk_category!=None:
        params.append(risk_category)
        filters += " log.risk_category=%s and"

    current_status = payload.get("current_status")
    if current_status!=None:
        params.append(risk_category)
        filters += " log.current_status=%s and"

    case_owner = payload.get("case_owner")
    if case_owner!=None:
        params.append(case_owner)
        filters += " log.case_owner=%s and"

    start_date = payload.get("from_date")
    if start_date!=None:
        params.append(start_date)
        filters += " log.rfi_initiated_date between %s and %s and"
    else:
        params.append("1990-01-01")
        filters += " log.rfi_initiated_date between %s and %s and"

    end_date = payload.get("to_date")
    if end_date!=None:
        params.append(end_date)
    else:
        params.append("2100-01-01")

    filters=filters[0:-3]
    print(filters)


    params = tuple(params)
    print(params)



    try:
        conn = get_db_connection()


        query = '''select 
            log.rfi_reference,
            log.rfi_type,
            log.entity_type,
            log.query_types,
            log.email_subject,
            log.business_unit,
            log.business_unit_other,
            log.client_name,
            log.new_client_name,
            log.unique_id,
            log.risk_category,
            log.risk_category_details,
            log.country_incorporation,
            log.country_domicile,
            log.currencies,
            log.payment_type,
            log.banking_partners,
            log.counterparty_type,
            log.counterparties,
            log.case_owner,
            log.account_manager,
            log.case_handler,
            log.rfi_initiated_date,
            log.rfi_receiving_date,
            log.rfi_due_date,
            log.tat_days,
            log.current_status,
            log.created_at,
           cc."comments" as compliance_comments,
           rd."comments" as client_comments,
            sc."comments" as support_comments,
            coalesce((TO_DATE(NULLIF(clrfi.client_response_date, ''), 'YYYY-MM-DD') - TO_DATE(NULLIF(rfi_due_date, ''), 'YYYY-MM-DD')),0) AS TAT_Breach
           from rfi.rfi_records log
           left join rfi.rfi_records_compliance_comments cc
           	on cc.rfi_reference=log.rfi_reference 
           left join rfi.rfi_records_doc rd
             on rd.rfi_reference = log.rfi_reference
           left join  rfi.rfi_records_comments sc
           	on sc.rfi_reference =log.rfi_reference 
            left join rfi.clientresponse_log clrfi
            on clrfi.rfi_reference=log.rfi_reference
            where {search_filter} ;
                        '''.format(search_filter=filters)

        print(query)
        df = pd.read_sql(query, conn, params=params)

        # Convert DataFrame to list of dicts
        results = df.to_dict(orient="records")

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
        updatable_fields = ["email", "role", "status", "first_name", "last_name"]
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
            print(query)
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




@app.route("/external/add_rfi", methods=["POST"])
def external_add_rfi():
    try:
        payload = request.get_json(silent=True)
        print("Payload received:", payload)


        sql = '''
            INSERT INTO  rfi.rfi_records (
                rfi_reference,
                rfi_type,
                entity_type,
                query_types,
                email_subject,
                business_unit,
                business_unit_other,
                client_name,
                new_client_name,
                unique_id,
                risk_category,
                risk_category_details,
                country_incorporation,
                country_domicile,
                currencies,
                payment_type,
                banking_partners,
                counterparty_type,
                counterparties,
                case_owner,
                account_manager,
                case_handler,
                rfi_initiated_date,
                rfi_receiving_date,
                rfi_due_date,
                tat_days,
                query_types_detailed,
                current_status
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        '''

        print(sql)

        conn = get_db_connection()

        try:
            with conn, conn.cursor() as cur:
                cur.execute(sql, (
                    payload.get("rfi_reference"),
                    payload.get("rfi_type"),
                    payload.get("entity_type"),
                    payload.get("query_types"),
                    payload.get("email_subject"),
                    payload.get("business_unit"),
                    payload.get("business_unit_other"),
                    payload.get("client_name"),
                    payload.get("new_client_name"),
                    payload.get("unique_id"),
                    payload.get("risk_category"),
                    payload.get("risk_category_details"),
                    payload.get("country_incorporation"),
                    payload.get("country_domicile"),
                    payload.get("currencies"),
                    payload.get("payment_type"),
                    payload.get("banking_partners"),
                    payload.get("counterparty_type"),
                    payload.get("counterparties"),
                    payload.get("case_owner"),
                    payload.get("account_manager"),
                    payload.get("case_handler"),
                    payload.get("rfi_initiated_date"),
                    payload.get("rfi_receiving_date"),
                    payload.get("rfi_due_date"),
                    payload.get("tat_days"),
                    payload.get("query_types_detailed"),
                    "send-back-to-compliance"
                ))
        finally:
            conn.close()

        return jsonify({"ok": True}), 201

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"ok": False, "error": str(e)}), 500







if __name__ == '__main__':
    app.run(debug=True,host='0.0.0.0',port=5002)