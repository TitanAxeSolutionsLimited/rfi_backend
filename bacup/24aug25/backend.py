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

eastern = pytz.timezone('US/Eastern')

app = Flask(__name__)
CORS(app, methods=["GET", "POST", "PUT", "DELETE"],origins=["*"])


def gbg_get_application_list():
    global connection, cursor
    temp_df=pandas.DataFrame()
    try:
        connection = psycopg2.connect(
            user="postgres",
            password="gordon1234",
            host="95.217.43.28",
            port="5432",
            database="postgres"
        )

        cursor = connection.cursor()

        # SQL statement to select username and password from the users table
        select_query = """select * from postgres.public.gbg_application_list;"""

        df = pd.read_sql(select_query, connection)
        print(df)
        # Close the connection
        connection.close()

        return df

    except Exception as e:
        print("Error:", e)
        print(traceback.format_exc())
        return temp_df

    finally:
        if connection:
            cursor.close()
            connection.close()
            print("PostgreSQL connection is closed")

def gbg_get_login_details(username="",password=""):
    global connection, cursor
    try:
        connection = psycopg2.connect(
            user="postgres",
            password="gordon1234",
            host="95.217.43.28",
            port="5432",
            database="postgres"
        )

        cursor = connection.cursor()

        # SQL statement to select username and password from the users table
        select_query = """select ld.*,gu.first_name from postgres.public.gbg_login_details ld
                        left join postgres.public.gbg_users gu
                        on gu.user_id=ld.user_id
                        where ld.user_name='{username}'
                        and pass_word='{password}'
                        """

        df = pd.read_sql(select_query.format(username=username,password=password), connection)
        print(df)
        # Close the connection
        connection.close()

        print(len(df))
        if len(df)>0:

            # application_df=gbg_get_application_list()
            #
            # application_localref=str(df["app_localref"][0])
            #
            # application_localref=application_localref.split(";")
            #
            # app_list=[]
            # for i in range(len(application_localref)):
            #     for j in range(len(application_df)):
            #         if str(application_localref[i])==str(application_df["sno"][j]):
            #             app_list.append(application_df["application_name"][j])
            #         else:
            #             pass

            temp_dict={
                "verify_password":"200",
                "first_name":df["first_name"][0],
                "user_name":df["user_name"][0],
                "application_list":[]
            }
            return temp_dict
        else:
            temp_dict={
                "verify_password": "400",
                "first_name": "",
                "user_name": "",
                "application_list": []
            }
            return temp_dict

    except Exception as e:
        print("Error:", e)
        print(traceback.format_exc())
        temp_dict = {
            "verify_password": "500",
            "first_name": "",
            "user_name": "",
            "application_list": []
        }
        return temp_dict

    finally:
        if connection:
            cursor.close()
            connection.close()
            print("PostgreSQL connection is closed")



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




def get_position_list():
    global connection, cursor
    try:
        connection = psycopg2.connect(
            user="postgres",
            password="gordon1234",
            host="95.217.43.28",
            port="5432",
            database="postgres"
        )

        cursor = connection.cursor()

        # SQL statement to select username and password from the users table
        select_query = """select pos_id,position_val  from postgres.gbg.positions"""

        # Execute the SELECT query with username and password parameters
        cursor.execute(select_query)

        # Fetch a single row (if exists)
        row = cursor.fetchall()
        print(row)

        temp_dict={}
        for site_tup in row:
            temp_dict[site_tup[1]]=site_tup[0]


        print(temp_dict)


        return temp_dict


    except Exception as e:
        print("Error:", e)
        print(traceback.format_exc())
        return [],{}

    finally:
        if connection:
            cursor.close()
            connection.close()
            print("PostgreSQL connection is closed")


def get_login_details(username="",password=""):
    global connection, cursor
    try:
        connection = psycopg2.connect(
            user="postgres",
            password="gordon1234",
            host="95.217.43.28",
            port="5432",
            database="postgres"
        )

        cursor = connection.cursor()

        # SQL statement to select username and password from the users table
        select_query = """select ld.*,gu.first_name from postgres.public.gbg_login_details ld
                        left join postgres.public.gbg_users gu
                        on gu.user_id=ld.user_id
                        where ld.user_name={username}'
                        and pass_word='{password}'
                        """

        # Execute the SELECT query with username and password parameters
        cursor.execute(select_query.format(username=username,password=password))

        # Fetch a single row (if exists)
        row = cursor.fetchall()
        print(row)
        # If a row exists, credentials are valid
        list_users=[]
        temp_dict={}
        for site_tup in row:
            if site_tup[1] not in list_users:
                list_users.append(site_tup[1])
                temp_dict[site_tup[1]]=[site_tup[0]]
            else:
                site_list=temp_dict[site_tup[1]]
                site_list.append(site_tup[0])
                temp_dict[site_tup[1]]=site_list

        print(list_users)
        print(temp_dict)
        if list_users:
            # print("Credentials verified: Username and password exist in the database")
            return list_users,temp_dict
        else:
            print("Credentials not found in the database")
            return [],{}

    except Exception as e:
        print("Error:", e)
        print(traceback.format_exc())
        return [],{}

    finally:
        if connection:
            cursor.close()
            connection.close()
            print("PostgreSQL connection is closed")


def fetch_all_users():
    global connection, cursor
    try:
        connection = psycopg2.connect(
            user="postgres",
            password="gordon1234",
            host="95.217.43.28",
            port="5432",
            database="postgres"
        )

        cursor = connection.cursor()

        # SQL statement to select username and password from the users table
        select_query = """select user_id ,email 
                    from postgres.gbg.users_details p 
                    group by user_id,first_name ,last_name ,email 
                        """

        # Execute the SELECT query with username and password parameters
        cursor.execute(select_query)

        # Fetch a single row (if exists)
        row = cursor.fetchall()
        print(row)
        # If a row exists, credentials are valid

        temp_dict={}
        for site_tup in row:
            temp_dict[site_tup[0]] = [site_tup[1]]



        print(temp_dict)

        return temp_dict


    except Exception as e:
        print("Error:", e)
        print(traceback.format_exc())
        return {}

    finally:
        if connection:
            cursor.close()
            connection.close()
            print("PostgreSQL connection is closed")

def update_users(email="",update_dict={}):
    global connection, cursor
    temp_dict={}
    try:
        connection = psycopg2.connect(
            user="postgres",
            password="gordon1234",
            host="95.217.43.28",
            port="5432",
            database="postgres"
        )

        cursor = connection.cursor()

        # SQL statement to select username and password from the users table
        select_query = """update postgres.gbg.users_details
                        SET first_name  = '{first_name}'
                        and last_name ='{last_name}'
                        and date_of_birth ='{date_of_birth}'
                        and active ='{active}'
                        and position_id ='{position_id}'
                        and email ='{updated_email}'
                        where email='{email}'
                        """

        # Execute the SELECT query with username and password parameters
        cursor.execute(select_query.format(email=email,first_name=update_dict['first_name'],
                                           last_name=update_dict['last_name'],date_of_birth=update_dict['date_of_birth'],
                                           active=update_dict['active'],position_id=update_dict['position_id'],
                                           updated_email=update_dict['updated_email']))


        connection.commit()


        temp_dict['status']='200'


        print(temp_dict)

        return temp_dict


    except Exception as e:
        print("Error:", e)
        print(traceback.format_exc())
        temp_dict['status'] = '400'
        return temp_dict

    finally:
        if connection:
            cursor.close()
            connection.close()
            print("PostgreSQL connection is closed")


# Map payload to DB fields
# Boolean conversion
def str_to_bool(v):
    return True if str(v).lower() in ('yes', 'true', '1') else False

# Date conversion
def str_to_date(v):
    if not v:
        return None
    return datetime.strptime(v, "%Y-%m-%d").date()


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



@app.route('/gbg_verify_login', methods=['POST'])
def login_check_func():
    if request.method == 'POST':
        temp_dict={}
        data=request.get_json()

        username=data["user_name"]
        password=data["password"]

        temp_dict=gbg_get_login_details(username=username, password=password)

        return temp_dict

    else:
        return 'Only POST requests are allowed', 405

@app.route('/get_position_list', methods=['GET'])
def get_position_func():
    if request.method == 'GET':
        try:
            position_dict=get_position_list()


            obj={
                "status":200,
                "position_dict":position_dict
            }

            return obj

        except:
            print(traceback.format_exc())
            obj = {
                "status": 401,
                "position_dict": {}
            }

            return obj

    else:
        obj={
            "status":400,
            "position_dict": {}
        }

        return obj


@app.route('/get_user_list', methods=['GET'])
def get_user_func():
    if request.method == 'GET':
        try:
            user_dict=fetch_all_users()


            obj={
                "status":200,
                "user_dict":user_dict
            }

            return obj

        except:
            print(traceback.format_exc())
            obj = {
                "status": 401,
                "user_dict": {}
            }

            return obj

    else:
        obj={
            "status":400,
            "user_dict": {}
        }

        return obj




@app.route('/create_user', methods=['POST'])
def create_user_func():
    if request.method == 'POST':
        try:
            data=request.get_json()

            first_name=data["firstName"]
            last_name=data["lastName"]
            thumbnail=str(data["profilePhoto"]).split("base64,")[1]

            file_loc=convert_to_png(base64_string=thumbnail)


            date_of_birth=data["dob"]
            active=data["isActive"]
            position_id=data["position"]
            email=data["email"]



            insert_user_list(user_id="{}.{}".format(first_name,last_name), first_name=first_name,last_name=last_name,
                             thumbnail=file_loc,
                             date_of_birth=date_of_birth, active=active,
                             position_id=position_id,created_by="mustajab.ahmad",
                             email=email)


            obj={
                "status":200,
                "description":"Data inserted succesfully"
            }

            return obj

        except:
            print(traceback.format_exc())
            obj = {
                "status": 401,
                "description": "Error in insertion"
            }

            return obj

    else:
        obj={
            "status":400,
            "description":"Only send POST request"
        }

        return obj


@app.route('/update_user', methods=['POST'])
def update_user_func():
    if request.method == 'POST':
        try:
            data=request.get_json()
            temp_dict={}

            temp_dict['first_name']=data["firstName"]
            temp_dict['last_name']=data["lastName"]
            temp_dict['date_of_birth']=data["dob"]
            temp_dict['active']=data["isActive"]
            temp_dict['position_id']=data["position"]
            temp_dict['updated_email'] = data["email"]

            email=data["user_email"]

            update_users(email=email,update_dict=temp_dict)


            obj={
                "status":200,
                "description":"Data inserted succesfully"
            }

            return obj

        except:
            print(traceback.format_exc())
            obj = {
                "status": 401,
                "description": "Error in insertion"
            }

            return obj

    else:
        obj={
            "status":400,
            "description":"Only send POST request"
        }

        return obj




if __name__ == '__main__':
    app.run(debug=True,host='0.0.0.0',port=5002)