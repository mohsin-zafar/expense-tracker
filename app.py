from flask import Flask, render_template, request, redirect, send_file
import csv
import os
from datetime import datetime
import matplotlib.pyplot as plt

app = Flask(__name__)
CSV_FILE = 'expenses.csv'
CATEGORIES = ['Food', 'Travel', 'Rent', 'Shopping', 'Misc']
CHARTS_DIR = 'static'

# --- Data Functions ---
def add_expense(title, amount, category, date):
    with open(CSV_FILE, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([title, amount, category, date])

def load_expenses():
    expenses = []
    if not os.path.exists(CSV_FILE):
        return expenses
    with open(CSV_FILE, 'r', newline='', encoding='utf-8') as f:
        reader = csv.reader(f)
        next(reader, None)
        for row in reader:
            if len(row) == 4:
                expenses.append(row)
    return expenses

def delete_expense(index):
    expenses = load_expenses()
    if 0 <= index < len(expenses):
        del expenses[index]
        with open(CSV_FILE, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Title', 'Amount', 'Category', 'Date'])
            writer.writerows(expenses)

def export_expenses(filename):
    expenses = load_expenses()
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['Title', 'Amount', 'Category', 'Date'])
        writer.writerows(expenses)

def get_category_totals(expenses):
    totals = {cat: 0 for cat in CATEGORIES}
    for _, amount, category, _ in expenses:
        if category in totals:
            totals[category] += float(amount)
    return totals

def generate_pie_chart(expenses):
    category_totals = get_category_totals(expenses)
    labels = [cat for cat, total in category_totals.items() if total > 0]
    sizes = [total for total in category_totals.values() if total > 0]
    plt.figure(figsize=(5,5))
    plt.pie(sizes, labels=labels, autopct='%1.1f%%')
    plt.title('Expenses by Category')
    path = os.path.join(CHARTS_DIR, 'pie_chart.png')
    plt.savefig(path)
    plt.close()
    return path

def generate_line_chart(expenses):
    date_totals = {}
    for _, amount, _, date in expenses:
        date_totals[date] = date_totals.get(date, 0) + float(amount)
    dates = sorted(date_totals.keys())
    totals = [date_totals[d] for d in dates]
    plt.figure(figsize=(7,4))
    plt.plot(dates, totals, marker='o')
    plt.xticks(rotation=45)
    plt.title('Expenses Over Time')
    plt.xlabel('Date')
    plt.ylabel('Total')
    plt.tight_layout()
    path = os.path.join(CHARTS_DIR, 'line_chart.png')
    plt.savefig(path)
    plt.close()
    return path

# --- Flask Routes ---
@app.route('/', methods=['GET'])
def index():
    expenses = load_expenses()
    filter_category = request.args.get('filter_category', '')
    sort_by = request.args.get('sort_by', 'date')
    filtered = expenses
    if filter_category and filter_category in CATEGORIES:
        filtered = [e for e in expenses if e[2] == filter_category]
    if sort_by == 'amount':
        filtered.sort(key=lambda x: float(x[1]), reverse=True)
    else:
        filtered.sort(key=lambda x: x[3], reverse=True)
    total = sum(float(e[1]) for e in filtered)
    category_totals = get_category_totals(filtered)
    today = datetime.today().strftime('%Y-%m-%d')
    return render_template('index.html', expenses=filtered, total=f'{total:.2f}',
                           category_totals=category_totals, categories=CATEGORIES,
                           today=today, filter_category=filter_category, sort_by=sort_by)

@app.route('/add', methods=['POST'])
def add():
    title = request.form['title']
    amount = request.form['amount']
    category = request.form['category']
    date = request.form['date']
    add_expense(title, amount, category, date)
    return redirect('/')

@app.route('/delete', methods=['POST'])
def delete():
    idx = int(request.form['index'])
    delete_expense(idx)
    return redirect('/')

@app.route('/pie_chart')
def pie_chart():
    expenses = load_expenses()
    generate_pie_chart(expenses)
    return render_template('pie_chart.html')

@app.route('/line_chart')
def line_chart():
    expenses = load_expenses()
    generate_line_chart(expenses)
    return render_template('line_chart.html')

@app.route('/export')
def export():
    path = 'exported_expenses.csv'
    export_expenses(path)
    return send_file(path, as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True)
