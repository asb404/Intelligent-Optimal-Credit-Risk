from PyPDF2 import PdfReader
import re
import csv


files = [
    "credit_card_bill_statement.pdf"
]

monthMapping = {
    "1": "January",
    "2": "February",
    "3": "March",
    "4": "April",
    "5": "May",
    "6": "June",
    "7": "July",
    "8": "August",
    "9": "September",
    "10": "October",
    "11": "November",
    "12": "December"
}

# Name: {"Januray": [credit limit, new balance, previous balance, payment_amount]}

statementRecords = {}

for file in files:
    reader = PdfReader(file)

    page = reader.pages[0]
    text = page.extract_text()
    # print(text)

    new_balance = float(re.search(r"New Balance \$(.*)", text).group(1).replace(',',''))
    previous_balance = float(re.search(r"Previous Balance \$(.*)", text).group(1).replace(',',''))
    credit_limit = float(re.search(r"\nCredit Limit \$(.*)", text).group(1).replace(',',''))
    customer_name = re.search(r"([A-Z][A-Z\.]*\s[A-Z][A-Z\.]*\s?[A-Z]*)\n", text).group(1)
    opening_date = re.search(r"Opening/Closing Date (\d{2}/\d{2}/\d{2}) - (\d{2}/\d{2}/\d{2})", text).group(1)
    closing_date = re.search(r"Opening/Closing Date (\d{2}/\d{2}/\d{2}) - (\d{2}/\d{2}/\d{2})", text).group(2)

    # Print extracted details
    print("New Balance:", new_balance)
    print("Previous Balance:", previous_balance)
    print("Credit Limit:", credit_limit)
    print("Customer Name:", customer_name)
    print("Opening Date:", opening_date)
    print("Closing Date:", closing_date)

    key = f"{monthMapping[opening_date[0:2]]}/{opening_date[-2:]}"

    if customer_name not in statementRecords:
        statementRecords[customer_name] = {}
    
    # New Customer
    if not statementRecords[customer_name]:
        statementRecords[customer_name][key] = [credit_limit, new_balance, previous_balance, 0]
    # Old Customer
    else:
        lastMonthRecords = statementRecords[customer_name].keys()[-1]
        lastMonthBalance = statementRecords[customer_name][lastMonthRecords][1]

        statementRecords[customer_name][key] = [credit_limit, new_balance, previous_balance, lastMonthBalance - previous_balance]

print(statementRecords)

columns = set()
rows = []

for customer, monthly_data in statementRecords.items():
    row = {'Customer': customer}
    for month, values in monthly_data.items():
        month_key = month.replace("/", "_")
        row[f'BILL_AMOUNT_{month_key}'] = values[1]  # Bill amount
        row[f'PAY_AMOUNT_{month_key}'] = values[3]  # Payment amount
        row[f'PAY_{month_key}'] = 0  # Pay column
        row['CREDIT_LIMIT'] = values[0]  # Credit limit
        columns.update([f'BILL_AMOUNT_{month_key}', f'PAY_AMOUNT_{month_key}', f'PAY_{month_key}'])
    rows.append(row)

# Add credit limit column
columns.add('CREDIT_LIMIT')
columns = ['Customer', 'CREDIT_LIMIT'] + sorted(col for col in columns if col != 'CREDIT_LIMIT')

# Write to CSV
csv_file = 'credit_card_data.csv'
with open(csv_file, 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=columns)
    writer.writeheader()
    writer.writerows(rows)

print(f"CSV file '{csv_file}' has been created.")