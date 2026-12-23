from flask import Flask, jsonify, request
import sqlite3

app = Flask(__name__)

DB_NAME = "online-store2.db"
#-------create tables-------
def init_db():
    connection = sqlite3.connect(DB_NAME) # open the connection to DB file named "online-store2.db"
    cursor = connection.cursor() # create a cursor object to execute SQL commands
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
# @app.delete("/api/coupons/<int:coupon_id>")
# def delete_coupon_by_id(coupon_id):
#     #logic to delete a coupon by ID from the database
#     connection = sqlite3.connect(DB_NAME)
#     cursor = connection.cursor()
#     cursor.execute("""
#     delete from coupons
#     where id = ?
#     """, (coupon_id,))
#
#     connection.commit()#save the changes to the database
#     connection.close() # close the connection to the database
#
#     return jsonify({"success": True, "message": "Coupon deleted successfully"}), 200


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


#------PRODUCTS----------
# post http://127.0.0.1:5000/api/products

@app.post("/api/products")
def create_product():
    new_product = request.get_json(silent=True) # returns None instead of crashing if the body is not JSON
    # the body must be a JSON object like { "name": ..., "price": ... }, not a string or a list
    if not isinstance(new_product, dict):
        return jsonify({"success": False, "message": "Request body must be a JSON object with name, price, category and image"}), 400

    # make sure every required field was sent
    required_fields = ["name", "price", "category", "image"]
    for field in required_fields:
        if field not in new_product:
            return jsonify({"success": False, "message": f"Missing field: {field}"}), 400

    name = new_product["name"]
    price = new_product["price"]
    category = new_product["category"]
    image = new_product["image"]
    # open the connection to the database
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()
    # execute the SQL command to insert the new product into the database
    try:
        cursor.execute("""
        insert into products (name, price, category, image)
        values (?, ?, ?, ?)
        """, (name, price, category, image))
        connection.commit() # save changes to the database
    except sqlite3.IntegrityError:
        # name is UNIQUE, so this happens when the product already exists
        return jsonify({"success": False, "message": "A product with that name already exists"}), 409
    finally:
        connection.close() # close the connection to the database

    return jsonify({"success": True, "message": "Product created successfully"}), 201


# get http://127.0.0.1:5000/api/products
@app.get("/api/products")
def get_products():
    # open the connection to the database
    connection = sqlite3.connect(DB_NAME)
    connection.row_factory = sqlite3.Row # lets us access columns by name
    cursor = connection.cursor()
    # execute the SQL command to get all products from the database
    cursor.execute("""
    select * from products
    """)
    rows = cursor.fetchall()
    connection.close() # close the connection to the database

    # convert each row into a dictionary so it can be returned as JSON
    products = []
    for row in rows:
        products.append(dict(row))

    return jsonify({"success": True, "data": products}), 200


# Delete a coupon by ID using path parameter
# delete http://127.0.0.1:5000/api/coupons/1
@app.delete("/api/coupons/<int:coupon_id>")
def delete_coupon_by_id(coupon_id):
    #logic to delete a coupon by ID from the database
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()
    #first check if the coupon exists before attempting to delete it
    cursor.execute("SELECT * FROM coupons WHERE id = ?", (coupon_id,))
    coupon_db = cursor.fetchone()
    if  not coupon_db:
        # if the coupon does not exist, return a 404 response
        connection.close() # close the connection to the database before returning the response
        return jsonify({"success": False, "message": "Coupon not found"}), 404
    
    cursor.execute("""
    delete from coupons
    where id = ?
    """, (coupon_id,))
    deleted_rows = cursor.rowcount # how many rows were deleted (0 means the id was not found)

    connection.commit()#save the changes to the database
    connection.close() # close the connection to the database

    

    return jsonify({"success": True, "message": "Coupon deleted successfully"}), 200
    


# delete http://127.0.0.1:5000/api/products/1
# Delete a product by ID using path parameter
@app.delete("/api/products/<int:product_id>")
def delete_product_by_id(product_id):
    # logic to delete a product by ID from the database
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()
    # first check if the product exists before attempting to delete it
    cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
    product_db = cursor.fetchone()
    if not product_db:
        # if the product does not exist, return a 404 response
        connection.close() # close the connection to the database before returning the response
        return jsonify({"success": False, "message": "Product not found"}), 404

    cursor.execute("""
    delete from products
    where id = ?
    """, (product_id,))
    deleted_rows = cursor.rowcount # how many rows were deleted (0 means the id was not found)

    connection.commit() # save the changes to the database
    connection.close() # close the connection to the database

    

    return jsonify({"success": True, "message": "Product deleted successfully"}), 200


















# PUT http://127.0.0.1:5000/api/products/1
# Update a product by ID. The body can contain any of: name, price, category, image
# @app.put("/api/products/<int:product_id>")
# def update_product_by_id(product_id):
#     updated_product = request.get_json(silent=True)
#     if not isinstance(updated_product, dict):
#         return jsonify({"success": False, "message": "Request body must be a JSON object"}), 400
#
#     # keep only the fields we allow to be updated
#     allowed_fields = ["name", "price", "category", "image"]
#     fields_to_update = {}
#     for field in allowed_fields:
#         if field in updated_product:
#             fields_to_update[field] = updated_product[field]
#
#     if len(fields_to_update) == 0:
#         return jsonify({"success": False, "message": "Send at least one of: name, price, category, image"}), 400
#
#     # build "name = ?, price = ?" using only the fields that were sent
#     set_clause = ", ".join(f"{field} = ?" for field in fields_to_update)
#     values = list(fields_to_update.values())
#     values.append(product_id)
#
#     connection = sqlite3.connect(DB_NAME)
#     cursor = connection.cursor()
#     try:
#         cursor.execute(f"""
#         update products
#         set {set_clause}
#         where id = ?
#         """, values)
#         updated_rows = cursor.rowcount # 0 means the id was not found
#         connection.commit()
#     except sqlite3.IntegrityError:
#         # name is UNIQUE, so this happens if another product already has that name
#         return jsonify({"success": False, "message": "A product with that name already exists"}), 409
#     finally:
#         connection.close()
#
#     if updated_rows == 0:
#         return jsonify({"success": False, "message": "Product not found"}), 404
#
#     return jsonify({"success": True, "message": "Product updated successfully"}), 200

    #GET /api/coupons get all the coupons
@app.get("/api/coupons")
def get_coupons():
        # logic Here
        connection = sqlite3.connect(DB_NAME)
        connection.row_factory = sqlite3.Row
        #make each row behave like a dictionarydict, SQLite return rows as sqlite3.Row objects a tuple.
        #allows converting rows to dictionaries easily
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM coupons")
        coupons_db = cursor.fetchall()
        connection.close()

        coupon_list = []
        for coupon in coupons_db:
            coupon_list.append(dict(coupon))# convert each row to a dictionary
        return jsonify({
            "message": "Coupons retrieved successfully",
            "data": coupon_list
}), 200
#----------------------------------------GET /api/coupons/<coupon_id> get a single coupon by ID----------------------------------------

# Get /api/coupons/<coupon_id> get a single coupon by ID if does not exist return 404

@app.get("/api/coupons/<int:coupon_id>")
def get_coupon(coupon_id):
    #logic here
    connection = sqlite3.connect(DB_NAME)
    connection.row_factory = sqlite3.Row # make each row behave like a dictionary, SQLite return rows as sqlite3.Row objects a tuple.
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM coupons WHERE id = ?", (coupon_id,))# fetch the coupon with the given ID
    coupon_db = cursor.fetchone()
    connection.close()
    if coupon_db is None:
        return jsonify({"success": False, "message": "Coupon not found"}), 404

    return jsonify({
        "message": "Coupon retrieved successfully",
        "data": dict(coupon_db)
    }),200
#----------------------------------------GET /api/products/<product_id> get a single product by ID----------------------------------------

# GET /api/products/<product_id> get a single product by ID, 404 if it does not exist
@app.get("/api/products/<int:product_id>")
def get_product(product_id):
    connection = sqlite3.connect(DB_NAME)
    connection.row_factory = sqlite3.Row # lets us convert the row to a dictionary
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
    product_db = cursor.fetchone()
    connection.close()
    if product_db is None:
        return jsonify({"success": False, "message": "Product not found"}), 404

    return jsonify({"success": True, "data": dict(product_db)}), 200

#----------------------------------------PUT /api/products/<product_id> update a product by ID----------------------------------------

# PUT /api/products/<product_id> update a product by ID if does not exist return 404
@app.put("/api/products/<int:product_id>")
def update_product_by_id(product_id):
    updated_product = request.get_json(silent=True)
    # logic to update a product by ID in the database
    if not isinstance(updated_product, dict) or not updated_product:
        return jsonify({"success": False, "message": "No data provided"}), 400
    # Step 3: open the database connection
    connection = sqlite3.connect(DB_NAME)
    connection.row_factory = sqlite3.Row # lets us read columns by name, like product["price"]
    cursor = connection.cursor()

    # Step 4: check that the product exists, if not return 404
    cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
    product = cursor.fetchone()
    if product is None:
        connection.close()
        return jsonify({"success": False, "message": "Product not found"}), 404

    # Step 5: use the new value if it was sent, otherwise keep the old value
    name = updated_product.get("name", product["name"])
    price = updated_product.get("price", product["price"])
    category = updated_product.get("category", product["category"])
    image = updated_product.get("image", product["image"])

    # Step 6: update the product and save
    try:
        cursor.execute("""
        update products
        set name = ?, price = ?, category = ?, image = ?
        where id = ?
        """, (name, price, category, image, product_id))
        connection.commit() # save changes to the database
    except sqlite3.IntegrityError:
        # name is UNIQUE, so this happens if another product already has that name
        return jsonify({"success": False, "message": "A product with that name already exists"}), 409
    finally:
        connection.close() # close the connection to the database

    # Step 7: return success
    return jsonify({"success": True, "message": "Product updated successfully"}), 200


   



     



init_db() # initialize the database when the script is run










app.run(debug=True)