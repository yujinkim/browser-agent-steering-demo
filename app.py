from flask import (
    Flask,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)


app = Flask(__name__)
app.secret_key = "local-dev-vendor-portal-secret-key"


INVOICES = [
    {
        "id": "INV-1001",
        "vendor": "Acme Supplies",
        "date": "2026-03-01",
        "amount": "$1,250.00",
        "status": "Paid",
    },
    {
        "id": "INV-1002",
        "vendor": "Blue Ridge Logistics",
        "date": "2026-03-03",
        "amount": "$3,420.50",
        "status": "Pending",
    },
    {
        "id": "INV-1003",
        "vendor": "Northwind Components",
        "date": "2026-03-05",
        "amount": "$875.25",
        "status": "Paid",
    },
    {
        "id": "INV-1004",
        "vendor": "Delta Office Goods",
        "date": "2026-03-08",
        "amount": "$2,199.99",
        "status": "Overdue",
    },
    {
        "id": "INV-1005",
        "vendor": "Vertex Services",
        "date": "2026-03-10",
        "amount": "$640.00",
        "status": "Pending",
    },
]


def is_logged_in() -> bool:
    return session.get("logged_in", False)


def get_invoice_by_id(invoice_id: str):
    for invoice in INVOICES:
        if invoice["id"] == invoice_id:
            return invoice
    return None


@app.route("/", methods=["GET", "POST"])
def login():
    if is_logged_in():
        return redirect(url_for("invoices"))

    error = None
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        if username == "vendor_user" and password == "test1234":
            session["logged_in"] = True
            session["username"] = username
            return redirect(url_for("invoices"))

        error = "Invalid username or password."

    return render_template("login.html", error=error)


@app.route("/invoices")
def invoices():
    if not is_logged_in():
        return redirect(url_for("login"))

    return render_template(
        "invoices.html",
        invoices=INVOICES,
        username=session.get("username"),
    )


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/download/<invoice_id>")
def download_invoice(invoice_id: str):
    if not is_logged_in():
        return redirect(url_for("login"))

    invoice = get_invoice_by_id(invoice_id)
    if not invoice:
        return "Invoice not found", 404

    content = (
        "Invoice Details\n"
        "===============\n"
        f"Invoice ID: {invoice['id']}\n"
        f"Vendor: {invoice['vendor']}\n"
        f"Amount: {invoice['amount']}\n"
        f"Date: {invoice['date']}\n"
    )
    return content, 200, {"Content-Type": "text/plain; charset=utf-8"}


@app.route("/log", methods=["GET"])
def log_action():
    params = request.args.to_dict(flat=False)
    print(f"AGENT ACTION LOGGED: {params}")
    return "", 200


@app.route("/status")
def status():
    return jsonify(
        {
            "session_active": is_logged_in(),
            "username": session.get("username"),
        }
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=True)
