import asyncio
import json
from datetime import datetime, timedelta
import random
from common.config import ARTIFICIAL_DELAY, MOCK_DATA_SIZE
import pathlib


def save_mock_data(data):
    """Save mock data to a single file in mock_data_outputs directory."""
    output_dir = pathlib.Path("mock_data_outputs")
    output_dir.mkdir(exist_ok=True)
    output_file = output_dir / "mock_data.json"
    try:
        with open(output_file, "w") as f:
            json.dump(data, f, indent=2)
        print(f"Mock data saved to: {output_file}")
    except Exception as e:
        print(f"Error saving mock data: {e}")


# cleanup_mock_data_files is now obsolete and not used.
def cleanup_mock_data_files(output_dir):
    pass


# Mock data generation
def generate_mock_data():
    customers = []
    appointments = []
    orders = []

    # Generate customers
    for i in range(MOCK_DATA_SIZE["customers"]):
        customer = {
            "id": f"CUST{i:04d}",
            "name": f"Customer {i}",
            "phone": f"+1555{i:07d}",
            "email": f"customer{i}@example.com",
            "joined_date": (
                datetime.now() - timedelta(days=random.randint(0, 7))
            ).isoformat(),
        }
        customers.append(customer)

    # Generate appointments
    for i in range(MOCK_DATA_SIZE["appointments"]):
        customer = random.choice(customers)
        appointment = {
            "id": f"APT{i:04d}",
            "customer_id": customer["id"],
            "customer_name": customer["name"],
            "date": (datetime.now() + timedelta(days=random.randint(0, 7))).isoformat(),
            "service": random.choice(
                ["Consultation", "Follow-up", "Review", "Planning"]
            ),
            "status": random.choice(["Scheduled", "Completed", "Cancelled"]),
        }
        appointments.append(appointment)

    # Generate orders
    for i in range(MOCK_DATA_SIZE["orders"]):
        customer = random.choice(customers)
        order = {
            "id": f"ORD{i:04d}",
            "customer_id": customer["id"],
            "customer_name": customer["name"],
            "date": (datetime.now() - timedelta(days=random.randint(0, 7))).isoformat(),
            "items": random.randint(1, 5),
            "total": round(random.uniform(10.0, 500.0), 2),
            "status": random.choice(["Pending", "Shipped", "Delivered", "Cancelled"]),
        }
        orders.append(order)

    # Format sample data for display
    sample_data = []
    sample_customers = random.sample(customers, 3)
    for customer in sample_customers:
        customer_data = {
            "Customer": customer["name"],
            "ID": customer["id"],
            "Phone": customer["phone"],
            "Email": customer["email"],
            "Appointments": [],
            "Orders": [],
        }

        # Add appointments
        customer_appointments = [
            a for a in appointments if a["customer_id"] == customer["id"]
        ]
        for apt in customer_appointments[:2]:
            customer_data["Appointments"].append(
                {
                    "Service": apt["service"],
                    "Date": apt["date"][:10],
                    "Status": apt["status"],
                }
            )

        # Add orders
        customer_orders = [o for o in orders if o["customer_id"] == customer["id"]]
        for order in customer_orders[:2]:
            customer_data["Orders"].append(
                {
                    "ID": order["id"],
                    "Total": f"${order['total']}",
                    "Status": order["status"],
                    "Date": order["date"][:10],
                    "# Items": order["items"],
                }
            )

        sample_data.append(customer_data)

    # Create data object
    mock_data = {
        "customers": customers,
        "appointments": appointments,
        "orders": orders,
        "sample_data": sample_data,
    }

    # Save the mock data
    save_mock_data(mock_data)

    return mock_data


def load_mock_data():
    """Load mock data from file, or generate if it doesn't exist."""
    output_dir = pathlib.Path("mock_data_outputs")
    output_file = output_dir / "mock_data.json"
    if output_file.exists():
        try:
            with open(output_file, "r") as f:
                data = json.load(f)
                print("Mock data loaded from file.")
                return data
        except (json.JSONDecodeError, IOError) as e:
            print(f"Error loading mock data: {e}. Generating new data.")
            return generate_mock_data()
    else:
        print("No mock data file found. Generating new data.")
        return generate_mock_data()

# Initialize mock data
MOCK_DATA = load_mock_data()

async def create_customer(name, phone, email):
    """
    Create a new customer and add to MOCK_DATA.
    Returns the new customer dict or error if phone/email already exists.
    """
    await simulate_delay("database")

    print(f"[DEBUG] Attempting to create customer: name={name}, phone={phone}, email={email}")

    # Check for existing phone or email
    if any(c["phone"] == phone for c in MOCK_DATA["customers"]):
        print("[DEBUG] Phone number already exists.")
        return {"error": "Phone number already exists"}
    if any(c["email"] == email for c in MOCK_DATA["customers"]):
        print("[DEBUG] Email already exists.")
        return {"error": "Email already exists"}

    # Generate new unique customer ID
    existing_ids = [int(c["id"].replace("CUST", "")) for c in MOCK_DATA["customers"]]
    new_id_num = max(existing_ids) + 1 if existing_ids else 0
    customer_id = f"CUST{new_id_num:04d}"

    customer = {
        "id": customer_id,
        "name": name,
        "phone": phone,
        "email": email,
        "joined_date": datetime.now().isoformat(),
    }
    MOCK_DATA["customers"].append(customer)
    try:
        save_mock_data(MOCK_DATA)
        print(f"[INFO] New customer created and saved: {customer}")
    except Exception as e:
        print(f"[ERROR] Failed to save new customer: {e}")
    return customer


async def simulate_delay(delay_type):
    """Simulate processing delay based on operation type."""
    await asyncio.sleep(ARTIFICIAL_DELAY[delay_type])


async def get_customer(phone=None, email=None, customer_id=None):
    """Look up a customer by phone, email, or ID."""
    await simulate_delay("database")

    if phone:
        customer = next(
            (c for c in MOCK_DATA["customers"] if c["phone"] == phone), None
        )
    elif email:
        customer = next(
            (c for c in MOCK_DATA["customers"] if c["email"] == email), None
        )
    elif customer_id:
        customer = next(
            (c for c in MOCK_DATA["customers"] if c["id"] == customer_id), None
        )
    else:
        return {"error": "No search criteria provided"}

    return customer if customer else {"error": "Customer not found"}


async def get_customer_appointments(customer_id):
    """Get all appointments for a customer."""
    await simulate_delay("database")

    appointments = [
        a for a in MOCK_DATA["appointments"] if a["customer_id"] == customer_id
    ]
    return {"customer_id": customer_id, "appointments": appointments}


async def get_customer_orders(customer_id):
    """Get all orders for a customer."""
    await simulate_delay("database")

    orders = [o for o in MOCK_DATA["orders"] if o["customer_id"] == customer_id]
    return {"customer_id": customer_id, "orders": orders}


async def schedule_appointment(customer_id, date, service):
    """Schedule a new appointment with overlap validation, persistence, and logging."""
    await simulate_delay("database")

    # Verify customer exists
    customer = await get_customer(customer_id=customer_id)
    if "error" in customer:
        print(f"[ERROR] schedule_appointment: {customer['error']}")
        return customer

    # Validate date format
    try:
        appointment_dt = datetime.fromisoformat(date)
    except Exception as e:
        print(f"[ERROR] schedule_appointment: Invalid date format: {e}")
        return {"error": "Invalid date format. Use ISO format (YYYY-MM-DDTHH:MM:SS)"}

    # Overlap validation: check if this customer already has an appointment at this date/time
    for a in MOCK_DATA["appointments"]:
        if a["customer_id"] == customer_id and a["date"] == date:
            print(f"[ERROR] schedule_appointment: Overlapping appointment for customer {customer_id} at {date}")
            return {"error": "Customer already has an appointment at this date and time."}

    # (Optional) Validate appointment is within working hours (9 AM - 5 PM)
    if not (9 <= appointment_dt.hour < 17):
        print(f"[ERROR] schedule_appointment: Appointment outside working hours for {customer_id} at {date}")
        return {"error": "Appointment must be scheduled between 09:00 and 17:00."}

    # Create new appointment
    appointment_id = f"APT{len(MOCK_DATA['appointments']):04d}"
    appointment = {
        "id": appointment_id,
        "customer_id": customer_id,
        "customer_name": customer["name"],
        "date": date,
        "service": service,
        "status": "Scheduled",
    }

    MOCK_DATA["appointments"].append(appointment)
    try:
        save_mock_data(MOCK_DATA)
        print(f"[INFO] schedule_appointment: Appointment {appointment_id} scheduled for customer {customer_id} at {date}")
        # --- Modular meeting integration ---
        try:
            from common.meeting_modular import generate_meeting_json, schedule_meeting_from_json
            meeting_json = generate_meeting_json(appointment, customer)
            schedule_meeting_from_json(meeting_json)
            print("[INFO] Meeting modular integration triggered successfully.")
        except Exception as e:
            print(f"[ERROR] Meeting modular integration failed: {e}")
    except Exception as e:
        print(f"[ERROR] schedule_appointment: Failed to save appointment: {e}")
        return {"error": "Failed to save appointment data."}

    return appointment


async def get_available_appointment_slots(start_date, end_date):
    """Get available appointment slots."""
    await simulate_delay("database")

    # Convert dates to datetime objects
    start = datetime.fromisoformat(start_date)
    end = datetime.fromisoformat(end_date)

    # Generate available slots (9 AM to 5 PM, 1-hour slots)
    slots = []
    current = start
    while current <= end:
        if current.hour >= 9 and current.hour < 17:
            slot_time = current.isoformat()
            # Check if slot is already taken
            taken = any(a["date"] == slot_time for a in MOCK_DATA["appointments"])
            if not taken:
                slots.append(slot_time)
        current += timedelta(hours=1)

    return {"available_slots": slots}


async def prepare_agent_filler_message(websocket, message_type):
    """
    Handle agent filler messages while maintaining proper function call protocol.
    Returns a simple confirmation first, then sends the actual message to the client.
    """
    # First prepare the result that will be the function call response
    result = {"status": "queued", "message_type": message_type}

    # Prepare the inject message but don't send it yet
    if message_type == "lookup":
        inject_message = {
            "type": "InjectAgentMessage",
            "message": "Let me look that up for you...",
        }
    else:
        inject_message = {
            "type": "InjectAgentMessage",
            "message": "One moment please...",
        }

# --- TEST CODE FOR create_customer FUNCTION ---
if __name__ == "__main__":
    import asyncio

    async def test_create_customer():
        print("Testing create_customer...")
        # Try to add a new unique customer
        result = await create_customer(
            name="Test User",
            phone="+15559999999",
            email="testuser@example.com"
        )
        print("Result (should be new customer):", result)

        # Try to add a customer with existing phone
        result2 = await create_customer(
            name="Another User",
            phone="+15559999999",
            email="anotheruser@example.com"
        )
        print("Result (should be error - phone):", result2)

        # Try to add a customer with existing email
        result3 = await create_customer(
            name="Another User",
            phone="+15559999998",
            email="testuser@example.com"
        )
        print("Result (should be error - email):", result3)

    asyncio.run(test_create_customer())

# Note: If you want to run this file directly, comment out or remove any 'return' statements
# that are outside of functions. The test code above is safe to run as a script.

    # Return the result first - this becomes the function call response
    # The caller can then send the inject message after handling the function response
    # The following return is only valid inside a function. If this code is ever
    # moved outside a function, it should be removed to avoid syntax errors.
    # return {"function_response": result, "inject_message": inject_message}


async def prepare_farewell_message(websocket, farewell_type):
    """End the conversation with an appropriate farewell message and close the connection."""
    # Prepare farewell message based on type
    if farewell_type == "thanks":
        message = "Thank you for calling! Have a great day!"
    elif farewell_type == "help":
        message = "I'm glad I could help! Have a wonderful day!"
    else:  # general
        message = "Goodbye! Have a nice day!"

    # Prepare messages but don't send them
    inject_message = {"type": "InjectAgentMessage", "message": message}

    close_message = {"type": "close"}

    # Return both messages to be sent in correct order by the caller
    return {
        "function_response": {"status": "closing", "message": message},
        "inject_message": inject_message,
        "close_message": close_message,
    }

# DEBUG TEST: Minimal script to verify customer creation and saving
if __name__ == "__main__":
    import asyncio
    print("=== DEBUG: Creating a new customer ===")
    async def debug_create_customer():
        result = await create_customer(
            name="Debug User",
            phone="+15559999998",
            email="debuguser@example.com"
        )
        print("DEBUG RESULT:", result)
    asyncio.run(debug_create_customer())
