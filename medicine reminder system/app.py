from flask import Flask, request, render_template_string
import pywhatkit
import threading
import time
from datetime import datetime

app = Flask(__name__)

reminders = []

# 🎨 UI with all fields
html_page = """
<!DOCTYPE html>
<html>
<head>
    <title>Medicine Reminder</title>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        body {
            font-family: 'Segoe UI', sans-serif;
            background: linear-gradient(to right, #4facfe, #00f2fe);
            display: flex;
            justify-content: center;
            align-items: center;
            height: 100vh;
        }
        .card {
            background: white;
            padding: 25px;
            border-radius: 15px;
            width: 330px;
            text-align: center;
            box-shadow: 0px 10px 25px rgba(0,0,0,0.2);
        }
        input {
            width: 90%;
            padding: 10px;
            margin: 6px 0;
            border-radius: 8px;
            border: 1px solid #ccc;
        }
        button {
            width: 95%;
            padding: 12px;
            border: none;
            border-radius: 8px;
            background: #4facfe;
            color: white;
            font-size: 16px;
            cursor: pointer;
        }
        .msg {
            margin-top: 10px;
            font-weight: bold;
            color: green;
        }
    </style>
</head>
<body>

<div class="card">
    <h2>💊 Medicine Reminder System</h2>

    <form method="post">
        <input type="text" name="name" placeholder="Patient Name" required>
        <input type="number" name="age" placeholder="Age" required>
        <input type="text" name="number" placeholder="+91XXXXXXXXXX" required>
        <input type="text" name="medicine" placeholder="Medicine Name" required>
        <input type="date" name="date" required>
        <input type="time" name="time" required>

        <button type="submit">Set Reminder</button>
    </form>

    <div class="msg">{{ msg }}</div>
</div>

</body>
</html>
"""

# 🔁 Background checker
def check_reminders():
    while True:
        try:
            now = datetime.now()
            current_date = now.strftime("%Y-%m-%d")
            current_time = now.strftime("%H:%M")

            for reminder in reminders:
                try:
                    if (reminder["date"] == current_date and
                        reminder["time"] == current_time and
                        not reminder["sent"]):

                        # 💬 Message format
                        message = f"""
Hello {reminder['name']} 👋

💊 Medicine Reminder
Medicine: {reminder['medicine']}
Time: {reminder['time']}

Take care! 😊
"""

                        pywhatkit.sendwhatmsg_instantly(
                            reminder["number"],
                            message,
                            wait_time=10
                        )

                        reminder["sent"] = True
                        print("✅ Message Sent:", reminder)

                except Exception as e:
                    print("❌ Error sending message:", e)

            time.sleep(30)

        except Exception as e:
            print("❌ Background Error:", e)
            time.sleep(30)


@app.route('/', methods=['GET', 'POST'])
def home():
    message = ""

    try:
        if request.method == 'POST':
            name = request.form.get('name')
            age = request.form.get('age')
            number = request.form.get('number')
            medicine = request.form.get('medicine')
            date = request.form.get('date')
            reminder_time = request.form.get('time')

            # Validation
            if not number.startswith("+"):
                raise ValueError("Phone number must include country code (+91...)")

            reminders.append({
                "name": name,
                "age": age,
                "number": number,
                "medicine": medicine,
                "date": date,
                "time": reminder_time,
                "sent": False
            })

            message = f"✅ Reminder set for {name} on {date} at {reminder_time}"

    except ValueError as ve:
        message = f"⚠️ {str(ve)}"

    except Exception as e:
        message = f"❌ Error: {str(e)}"

    return render_template_string(html_page, msg=message)


# Start background thread
threading.Thread(target=check_reminders, daemon=True).start()

if __name__ == '__main__':
    app.run(debug=True)