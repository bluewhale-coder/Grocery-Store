from flask import Flask,render_template
from flask_bcrypt import Bcrypt
from flask import request,redirect
from flask_mysqldb import MySQL
app=Flask(__name__)
bcrypt = Bcrypt(app)
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'root'
app.config['MYSQL_DB'] = 'shopverse'
mysql = MySQL(app)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        cur = mysql.connection.cursor()
        cur.execute(
            "INSERT INTO users(username,email,password) VALUES (%s,%s,%s)",
            (username, email, hashed_password)
        )
        mysql.connection.commit()
        cur.close()
        return redirect("/")
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE email=%s", (email,))
        user = cur.fetchone()
        cur.close()
        if user and bcrypt.check_password_hash(user[3], password):
            return "Login successful"
        else:
            return "Invalid credentials"
    return render_template("login.html")

@app.route("/add-product")
def add_product_page():
    return render_template("add_product.html")

@app.route("/edit-product/<int:id>", methods=["GET", "POST"])
def edit_product(id):
    cur = mysql.connection.cursor()
    if request.method == "POST":
        name = request.form["name"]
        description = request.form["description"]
        price = request.form["price"]
        cur.execute(
            "UPDATE products SET name=%s, description=%s, price=%s WHERE id=%s",
            (name, description, price, id)
        )
        mysql.connection.commit()
        cur.close()
        return redirect("/")
    cur.execute("SELECT * FROM products WHERE id=%s", (id,))
    product = cur.fetchone()
    cur.close()
    return render_template("edit_product.html", product=product)

@app.route("/add-product", methods=["POST"])
def add_product():
    name=request.form["name"]
    description=request.form["description"]
    price=request.form["price"]
    cur=mysql.connection.cursor()
    cur.execute(
        "INSERT INTO products(name,description,price) values (%s,%s,%s)",(name,description,price)
    )
    mysql.connection.commit()
    cur.close()
    return redirect("/")
@app.route("/delete-product/<int:id>")
def delete_product(id):
    cur = mysql.connection.cursor()
    cur.execute("delete from products where id=%s",(id,))
    mysql.connection.commit()
    cur.close()
    return redirect("/")
@app.route("/")
def home():
    cur=mysql.connection.cursor()
    cur.execute("SELECT * FROM products")
    products=cur.fetchall()
    cur.close()
    return render_template("index.html",products=products)

if __name__=="__main__":
    app.run(debug=True)
   