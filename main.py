
from datetime import date, timedelta
import json
import os


class HabitTracker:

    def __init__(self):
        self.habits = []
        self.filename = "habits.json"
        self.load_data()

    # Load data from JSON
    def load_data(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, "r") as file:
                    self.habits = json.load(file)
            except (json.JSONDecodeError, OSError):
                self.habits = []
        else:
            self.save_data()

    # Save data into JSON
    def save_data(self):
        with open(self.filename, "w") as file:
            json.dump(self.habits, file, indent=4)

    # Display menu
    def show_menu(self):
        print("\n========== HABIT TRACKER ==========")
        print("1. Add Habit")
        print("2. View Habits")
        print("3. Mark Habit Complete")
        print("4. Update Habit")
        print("5. Delete Habit")
        print("6. Weekly Statistics")
        print("7. Exit")
        print("===================================")

    # Add new habit
    def add_habit(self):
        habit_name = input("Enter habit name: ").strip()

        if not habit_name:
            print("Habit name cannot be empty.")
            return

        for habit in self.habits:
            if habit["name"].lower() == habit_name.lower():
                print("This habit already exists.")
                return

        self.habits.append({
            "name": habit_name,
            "completed_dates": []
        })

        self.save_data()
        print("Habit added successfully!")

    # View all habits
    def view_habits(self):
        if not self.habits:
            print("No habits found.")
            return

        print("\n========== YOUR HABITS ==========")

        for index, habit in enumerate(self.habits, start=1):
            status = (
                "Completed"
                if date.today().isoformat() in habit["completed_dates"]
                else "Pending"
            )

            print(f"{index}. {habit['name']} - {status}")

        print("================================")

    # Mark habit as complete
    def mark_complete(self):
        self.view_habits()

        if not self.habits:
            return

        try:
            choice = int(input("Enter habit number: "))

            if choice < 1 or choice > len(self.habits):
                print("Invalid habit number.")
                return

            habit = self.habits[choice - 1]
            today = date.today().isoformat()

            if today in habit["completed_dates"]:
                print("Habit already completed today.")
            else:
                habit["completed_dates"].append(today)
                self.save_data()
                print("Habit marked as completed!")

        except ValueError:
            print("Please enter a valid number.")

    # Update habit
    def update_habit(self):
        self.view_habits()

        if not self.habits:
            return

        try:
            choice = int(input("Enter habit number to update: "))

            if choice < 1 or choice > len(self.habits):
                print("Invalid habit number.")
                return

            new_name = input("Enter new habit name: ").strip()

            if not new_name:
                print("Habit name cannot be empty.")
                return

            for index, habit in enumerate(self.habits):
                if (
                    index != choice - 1
                    and habit["name"].lower() == new_name.lower()
                ):
                    print("This habit already exists.")
                    return

            self.habits[choice - 1]["name"] = new_name
            self.save_data()

            print("Habit updated successfully!")

        except ValueError:
            print("Please enter a valid number.")

    # Delete habit
    def delete_habit(self):
        self.view_habits()

        if not self.habits:
            return

        try:
            choice = int(input("Enter habit number to delete: "))

            if choice < 1 or choice > len(self.habits):
                print("Invalid habit number.")
                return

            deleted = self.habits.pop(choice - 1)
            self.save_data()

            print(f"{deleted['name']} deleted successfully!")

        except ValueError:
            print("Please enter a valid number.")

    # Calculate current streak
    def calculate_streak(self, habit):
        completed = set(habit["completed_dates"])
        today = date.today()

        if today.isoformat() in completed:
            current_day = today
        elif (today - timedelta(days=1)).isoformat() in completed:
            current_day = today - timedelta(days=1)
        else:
            return 0

        streak = 0

        while current_day.isoformat() in completed:
            streak += 1
            current_day -= timedelta(days=1)

        return streak

    # Weekly statistics
    def weekly_statistics(self):
        if not self.habits:
            print("No habits available for statistics.")
            return

        today = date.today()
        week_start = today - timedelta(days=6)

        total_possible = len(self.habits) * 7
        total_completed = 0

        print("\n========== WEEKLY STATISTICS ==========")
        print(f"Period: {week_start} to {today}")
        print("---------------------------------------")

        for habit in self.habits:
            completed = set(habit["completed_dates"])

            weekly_count = 0

            for day in range(7):
                check_date = week_start + timedelta(days=day)

                if check_date.isoformat() in completed:
                    weekly_count += 1

            total_completed += weekly_count

            percentage = (weekly_count / 7) * 100
            streak = self.calculate_streak(habit)

            print(f"\nHabit: {habit['name']}")
            print(f"Weekly Completion: {weekly_count}/7")
            print(f"Completion Percentage: {percentage:.2f}%")
            print(f"Current Streak: {streak} days")

        overall_percentage = (
            total_completed / total_possible
        ) * 100

        print("\n---------------------------------------")
        print(f"Total Completed: {total_completed}/{total_possible}")
        print(f"Overall Completion: {overall_percentage:.2f}%")
        print("=======================================")

    # Main application
    def run(self):

        while True:
            self.show_menu()

            choice = input("Enter your choice (1-7): ").strip()

            if choice == "1":
                self.add_habit()

            elif choice == "2":
                self.view_habits()

            elif choice == "3":
                self.mark_complete()

            elif choice == "4":
                self.update_habit()

            elif choice == "5":
                self.delete_habit()

            elif choice == "6":
                self.weekly_statistics()

            elif choice == "7":
                print("Thank you for using Habit Tracker!")
                break

            else:
                print("Invalid choice. Please select 1-7.")


# Start application
if __name__ == "__main__":
    tracker = HabitTracker()
    tracker.run()
