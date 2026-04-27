from multiprocessing import connection

from flask import *
import os
from flask_cors import CORS


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
upload_folder = os.path.join(BASE_DIR, "static", "images")

# This will CREATE the folders automatically on the server
os.makedirs(upload_folder, exist_ok=True)

# import pymysql module
# it helps create connection between python flask and mysqpl data
import pymysql

# Create flask app and give name
app = Flask(__name__)
CORS(app)

# configure the location to where your product images will be saved on your application
app.config["UPLOAD_FOLDER"] = "static/images"

# below is the signup route
@app.route("/api/signup", methods = ["POST"])
def signup():
    if request.method=="POST":
        # Extract diff details entered on form
        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]
        phone = request.form["phone"]

        # by use of print func lets print the datails sent with the upcoming request
        #print(username, email, password, phone)

        # establish a connection between flask/python and mysql
        connection = pymysql.connect(host="mysql-mutukuryan.alwaysdata.net", user="mutukuryan", password="modcom1234", database="mutukuryan_sokogarden")

        # create a cursor to execute  the sql queries
        cursor = connection.cursor()

        # structure on sql to insert the details received from the form
        # %s is a placeholder that stands in place of actual values
        sql = "INSERT INTO users(username,email,phone,password) VALUES(%s, %s, %s, %s)"

        # create a tuple that will hold all the data gotten from the form
        data = (username, email, phone, password)

        # by use of cursor, execute the sql as you replace the placeholdet with the values
        cursor.execute(sql, data)

        # commit the changes to the database
        connection.commit()


       
        return jsonify({"message": "User Registered successfully."})
   




# below is the signin route
@app.route("/api/signin", methods = ["POST"])
def signin():
    if request.method == "POST":
        # extract the two details entered on the form
        email = request.form["email"]
        password = request.form["password"]
        #print(email, password)

        # establish a connection to database
        connection = pymysql.connect(host="mysql-mutukuryan.alwaysdata.net",user= "mutukuryan", password="modcom1234", database="mutukuryan_sokogarden")

        # create a cursor
        cursor = connection.cursor()

        # structure the sql query that will check whether the email and password are correct
        sql = "SELECT * FROM users WHERE email = %s AND password = %s"

        # put the data into a tuple
        data=(email, password)

        # by use of cursor execut e the sql
        cursor.execute(sql, data)

        # checjk whether there are rows returned and store on a variable
        count= cursor.rowcount

        # if there are records returned it means the password and email are wrong
        if count == 0:
            return jsonify({"message": " Login Failed"})
        else:
            # there must be a user so we create a variable that will hold the details of the user fetched from database
            user= cursor.fetchone()
            # return the details to the frontend as well as a message
            return jsonify({"message": "User Logged in successfully.", "user":user})

        return jsonify({"message": "Sign In route accessed."})



# Below is the adding products route

@app.route("/api/add_product", methods =["POST"])
def add_product():
    if request.method == "POST":
        # extract data entered on the form
        product_name = request.form["product_name"]
        product_description = request.form["product_description"]
        product_cost = request.form["product_cost"]
        # product photo- fetched from files
        product_photo = request.files["product_photo"]

        # extract the filename of the product photo
        filename = product_photo.filename
        # by use of the os module ,we can extract the file path where the image is currently saved.
        photo_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        # save the product photo image into the new location
        product_photo.save(photo_path)

        # print to test whether you are receiving the details
       # print(product_name, product_description, product_cost, product_photo)

       # establish a connection to the db
        connection = pymysql.connect(host="mysql-mutukuryan.alwaysdata.net",user= "mutukuryan", password="modcom1234", database="mutukuryan_sokogarden")

        # create a cursor
        cursor = connection.cursor()

        # structure the sql query to insert product details from db
        sql = """INSERT INTO product_details(product_name, product_description, product_cost, product_photo) VALUES (%s, %s, %s, %s)"""

        # create a tuple that will hold data where they are currently held onto the diff variable declared
        data = (product_name, product_description, product_cost, filename)

        # use the cursor to execute the sql as you replace the placehlders wih actual data
        cursor.execute(sql, data)

        # commit the changes to db
        connection.commit()
        cursor.close()


        return jsonify({"message": "Product Added Successfully."})
   


# below is the route for fetching products
@app.route("/api/get_products", methods = ["GET"])
def get_products():
    # create a connection to the database
        connection = pymysql.connect(host="mysql-mutukuryan.alwaysdata.net",user= "mutukuryan", password="modcom1234", database="mutukuryan_sokogarden")
        # create a cursor
        cursor = connection.cursor(pymysql.cursors.DictCursor)

        #structure the query
        sql = "SELECT * FROM product_details"

        # execute the cursor
        cursor.execute(sql)

        #create a variable that will store the data fetched from the table
        products = cursor.fetchall()

        cursor.close()
        connection.close()





        return jsonify(products)
@app.route('/api/get_fullmeals')
def get_fullmeals():
    conn = mysql.connector.connect(
        host="your-db-host",
        user="your-db-user",
        password="your-db-password",
        database="your-db-name"
    )
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM fullmeals")
    meals = cursor.fetchall()
    conn.close()
    return jsonify(meals)



# Mpesa Payment Route/Endpoint
import requests
import datetime
import base64
from requests.auth import HTTPBasicAuth
 
@app.route('/api/make_payment', methods=['POST'])
def mpesa_payment():
    if request.method == 'POST':
        amount = request.form['amount']
        phone = request.form['phone']
        # GENERATING THE ACCESS TOKEN
        # create an account on safaricom daraja
        consumer_key = "GTWADFxIpUfDoNikNGqq1C3023evM6UH"
        consumer_secret = "amFbAoUByPV2rM5A"
 
        api_URL = "https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials"  # AUTH URL
        r = requests.get(api_URL, auth=HTTPBasicAuth(consumer_key, consumer_secret))
 
        data = r.json()
        access_token = "Bearer" + ' ' + data['access_token']
 
        #  GETTING THE PASSWORD
        timestamp = datetime.datetime.today().strftime('%Y%m%d%H%M%S')
        passkey = 'bfb279f9aa9bdbcf158e97dd71a467cd2e0c893059b10f78e6b72ada1ed2c919'
        business_short_code = "174379"
        data = business_short_code + passkey + timestamp
        encoded = base64.b64encode(data.encode())
        password = encoded.decode('utf-8')
 
        # BODY OR PAYLOAD
        payload = {
            "BusinessShortCode": "174379",
            "Password": "{}".format(password),
            "Timestamp": "{}".format(timestamp),
            "TransactionType": "CustomerPayBillOnline",
            "Amount": "1",  # use 1 when testing
            "PartyA": phone,  # change to your number
            "PartyB": "174379",
            "PhoneNumber": phone,
            "CallBackURL": "https://modcom.co.ke/api/confirmation.php",
            "AccountReference": "account",
            "TransactionDesc": "account"
        }
 
        # POPULAING THE HTTP HEADER
        headers = {
            "Authorization": access_token,
            "Content-Type": "application/json"
        }
 
        url = "https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest"  # C2B URL
 
        response = requests.post(url, json=payload, headers=headers)
        print(response.text)
        return jsonify({"message": "Please Complete Payment in Your Phone and we will deliver in minutes"})






 

# run application
app.run(debug=True)