
from http.server import HTTPServer, BaseHTTPRequestHandler
import json
from urllib.parse import parse_qs
import os

if not os.path.exists("expenses.json"):
    with open("expenses.json", "w") as f:
        json.dump([], f)

class MyServer(BaseHTTPRequestHandler):

    def do_GET(self):

        if self.path == "/style.css":
            with open("static/style.css", "rb") as f:
                css = f.read()

            self.send_response(200)
            self.send_header("Content-Type", "text/css")
            self.end_headers()
            self.wfile.write(css)
            return

        with open("expenses.json", "r") as f:
            expenses = json.load(f)

        if self.path.startswith("/delete/"):
            number = int(self.path.split("/")[-1])

            if 0 <= number < len(expenses):
                expenses.pop(number)

            with open("expenses.json", "w") as f:
                json.dump(expenses, f)

            self.send_response(303)
            self.send_header("Location", "/")
            self.end_headers()
            return

        income = 0
        expense = 0
        rows = ""

        for i in range(len(expenses)):
            item = expenses[i]

            if item["type"] == "Income":
                income += item["amount"]
            else:
                expense += item["amount"]

            rows += f"""
            <tr>
                <td>{item['title']}</td>
                <td>{item['category']}</td>
                <td>{item['type']}</td>
                <td>Rs. {item['amount']}</td>
                <td>{item['date']}</td>
                <td><a href="/delete/{i}">Delete</a></td>
            </tr>
            """

        balance = income - expense

        if rows == "":
            rows = "<tr><td colspan='6'>No Data Found</td></tr>"

        with open("templates/index.html", "r") as f:
            page = f.read()

        page = page.replace("{{income}}", str(income))
        page = page.replace("{{expense}}", str(expense))
        page = page.replace("{{balance}}", str(balance))
        page = page.replace("{{rows}}", rows)

        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        self.wfile.write(page.encode())

    def do_POST(self):

        length = int(self.headers["Content-Length"])
        data = self.rfile.read(length).decode()

        form = parse_qs(data)

        title = form["title"][0]
        amount = float(form["amount"][0])
        category = form["category"][0]
        type = form["type"][0]
        date = form["date"][0]

        with open("expenses.json", "r") as f:
            expenses = json.load(f)

        new_expense = {
            "title": title,
            "amount": amount,
            "category": category,
            "type": type,
            "date": date
        }

        expenses.append(new_expense)

        with open("expenses.json", "w") as f:
            json.dump(expenses, f)

        self.send_response(303)
        self.send_header("Location", "/")
        self.end_headers()


port = int(os.environ.get("PORT", 8000))

server = HTTPServer(("0.0.0.0", port), MyServer)

print("Expense Tracker Started")
print(f"Server running on port {port}")

server.serve_forever()
