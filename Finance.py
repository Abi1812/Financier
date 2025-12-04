import csv
import json
from datetime import datetime
from collections import defaultdict
import statistics

class FinanceTracker:
    def __init__(self, data_file = 'transactions.json'):
        self.data_file = data_file
        self.transactions = self.load_data()
        self.categories = ['groceries', 'dining', 'transport', 'utilities', 'entertainment','shopping', 'health', 'other']


    def load_data(self):
        try:
            with open(self.data_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return []

    def save_data(self):
        with open(self.data_file, 'w') as f:
            json.dump(self.transactions, f, indent=2)

    def add_transaction(self, date, description, amount, category):
        transaction = {
            'date': date,
            'description': description,
            'amount': float(amount),
            'category': category.lower()
        }
        self.transactions.append(transaction)
        self.save_data()
        print(f"Added: ${amount} - {description} ")

    def import_csv(self, filename):
        count = 0
        with open(filename, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                category = self.auto_categorize(row['description'])
                self.add_transaction(row['date'], row['description'], row['amount'], category)
                count += 1
        print(f"\n Imported {count} transactions")

    def auto_categorize(self, description):
                    desc=description.lower()

                    keywords =  {
                        'groceries': ['grocery', 'market', 'supermarket', 'food', 'whole foods'],
                        'dining': ['restaurant', 'cafe', 'coffee', 'pizza', 'burger', 'grabfood', 'foodpanda', 'indian food', 'foreign food'],
                        'transport': ['airline', 'grab', 'gojek', 'freenow', 'uber', 'metro', 'petrol', 'diesel', 'train', 'parking', 'air', 'toll', "servicing"],
                        'utilities': ['electric', 'water', 'internet', "wifi", "phone", 'bill', "gas","cleaning"],
                        'entertainment': ["broadcast", "cable TV", "netflix", "prime", "hotstar", "hbo", "peacock", "spotify", "robux", "fortnite", "in-game", "subscription"],
                        "shopping": ['amazon', 'shoppee', 'lazada', 'fairprice', 'designer', 'branded', 'mall', 'shopping', 'shein', 'haul', 'store', 'shopping', 'shop'],
                        "health":  ['hospital', 'pharmacy',  'medicines', 'insurance','medical', 'doctor', 'appointment', 'scan', 'gym', 'yoga', 'health', 'fitness']
                    }

                    for category, words in keywords.items():
                        if any(word in desc for word in words):
                            return category

                    return 'other'

    def view_summary(self, month = None):
        filtered = self.transactions

        if month:
            filtered = [t for t in self.transactions
                        if t['date'].startswith(month)]

        if not filtered:
            print("No transactions found")
            return

        category_totals = defaultdict(float)
        for t in filtered:
            category_totals[t['category']] += t['amount']

        total = sum(category_totals.values())

        print("\n" + "="*50)
        print(f"SPENDING SUMMARY {'for' + month if month else '(All time)'}")
        print("="*50)

        for category in sorted(category_totals.keys(),
                               key=lambda x: category_totals[x], reverse=True):
            amount = category_totals[category]
            percentage = (amount / total) * 100
            bar = '█' * int(percentage / 2)
            print(f"{category.capitalize():15} ${amount: 8.2f} ({percentage:5.1f}%) | {bar}")


        print("-"*50)
        print(f"{'Total': 15} ${total:8.2f}")
        print("="*50 + "\n")


    def monthly_comparison(self):
        monthly_totals = defaultdict(float)


        for t in self.transactions:
            month = t['date'][:7]
            monthly_totals[month] += t['amount']

        if len(monthly_totals) < 2:
            print("Need at least 2 months of data for comparison")
            return

        print("\n" + "="*50)
        print("MONTHLY SPENDING TREND")
        print("="*50)


        sorted_months = sorted(monthly_totals.keys())
        for month in sorted_months:
            amount = monthly_totals[month]
            bar = '█' * int(amount / 100)
            print(f"{month}: ${amount:8.2f} {bar}")


        amounts = [monthly_totals[m] for m in sorted_months]
        avg = statistics.mean(amounts)

        print("-"*50)
        print(f"Average monthly Spending: ${avg:.2f}")

        if len(amounts) >= 2:
            recent = amounts[-1]
            previous = amounts[-2]
            change = ((recent - previous) / previous) * 100
            direction = "↑" if change > 0 else "↓"
            print(f"Last month vs previous: {direction} {abs(change):.1f}%")


        print("="*50 + "\n")

    def top_expenses(self, limit = 10):
        sorted_transactions = sorted(self.transactions, key=lambda x: x['amount'], reverse=True)[:limit]
        print("\n" + "="*50)
        print(f"TOP {limit} EXPENSES")
        print("="*50)

        for i,t in enumerate(sorted_transactions, 1):
            print(f"{i:2}. ${t['amount']:8.2f} - {t['description'][:30]} ({t['date']})")

        print("="*50 + "\n")


def main():
        tracker = FinanceTracker()

        while True:
            print("\n Personal Finance Tracker")
            print("1. Add transaction")
            print("2. Import from csv")
            print("3. View summary(overall)")
            print("4. View Monthly Summary")
            print("5. Monthly Comparison")
            print("6. Top Expenses")
            print("7. Exit")

            choice = input("\nChoose an option:").strip()

            if choice == "1":
                date = input("Date (YYYY-MM-DD):").strip()
                desc = input("Description:").strip()
                amount = input("Amount:").strip()
                print(f"Categories: {', '.join(tracker.categories)}")
                category = input("Category:").strip()
                tracker.add_transaction(date, desc, amount, category)

            elif choice == "2":
                filename = input("CSV Filename:").strip()
                try:
                    tracker.import_csv(filename)
                except FileNotFoundError:
                    print("CSV File Not Found")

            elif choice == "3":
                tracker.view_summary()

            elif choice == "4":
                month = input("Month: (YYYY-MM): ").strip()
                tracker.view_summary(month)

            elif choice == "5":
                tracker.monthly_comparison()

            elif choice == '6':
                tracker.top_expenses()

            elif choice == '7':
                print("Goodbye")
                break

            else:
                print("Invalid input")

if __name__ == "__main__":
    main()

