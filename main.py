from flask import Flask, jsonify, request
import sqlite3

app = Flask(__name__)

DB_NAME = "online-store2.db"
#-------create tables-------
def init_db():
    connection = sqlite3.connect(DB_NAME) # open the connection to DB file named "online-store.db"
    cursor = connection.cursor() # create a cursor object to execute SQL commands
    # first check whether the coupon exists before deleting it.
    cursor.execute("""
    create Table If not Exists coupons (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        code TEXT NOT NULL UNIQUE,
        discount INTEGER NOT NULL
        
    )
    """)
  
    cursor.execute("""
    create Table If not Exists products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        price INTEGER NOT NULL,
        category TEXT NOT NULL,
        image TEXT NOT NULL
    )
    """)

    #-------end of create tables-------
    connection.commit()#save changes to the database
    connection.close() # close the connection to the database


#------COUPONS----------
# post http://127.0.0.1:5000/api/coupons

@app.post("/api/coupons")
def create_coupon():
    new_coupon = request.get_json()
    code = new_coupon["code"]
    discount = new_coupon["discount"]
    # open the connection to the database
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()
    # execute the SQL command to insert the new coupon into the database

    cursor.execute("""
    insert into coupons (code, discount)
    values (?, ?)
    """, (code, discount))

    connection.commit() # save changes to the database
    connection.close() # close the connection to the database

    return jsonify({"success": True, "message": "Coupon created successfully"}), 201


# Delete a coupon by ID using path parameter session 2
@app.delete("/api/coupons/<int:coupon_id>")
def delete_coupon_by_id(coupon_id):
    #logic to delete a coupon by ID from the database
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()
    cursor.execute("""
    delete from coupons
    where id = ?
    """, (coupon_id,))
    
    connection.commit()#save the changes to the database
    connection.close() # close the connection to the database

    return jsonify({"success": True, "message": "Coupon deleted successfully"}), 200


# PUT /api/coupons/<int:coupon_id>
@app.put("/api/coupons/<int:coupon_id>")
def update_coupon_by_id(coupon_id):
    #logic here
    updated_coupon = request.get_json()
    code = updated_coupon["code"]
    discount = updated_coupon["discount"]
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()
    # first check whether the coupon exists before updating it.
    # if the coupon does not exist, return a 400
    #allowed discounts for validation
    allowed_discounts = [10, 20, 30, 40, 50]  # example allowed discounts

    if discount not in allowed_discounts: 
        return jsonify({"success": False, "message": "Invalid discount value"}), 400
    cursor.execute("""
    update coupons
    set code = ?, discount = ?
    where id = ?
    """, (code, discount, coupon_id))
    connection.commit()
    connection.close()

    return jsonify({"success": True, "message": "Coupon updated successfully"}), 200


       
    
init_db() # initialize the database when the script is run










app.run(debug=True)