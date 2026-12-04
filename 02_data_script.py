import random
import json
import uuid
from datetime import datetime, timedelta
import pandas as pd

# ============================================================
# CONFIGURATION
# ============================================================

random.seed(42)

OUTPUT_FILE = "event_log.csv"

START_DATE = datetime(2026, 7, 1, 0, 0, 0)
END_DATE = datetime(2026, 11, 11, 23, 59, 59)

# ============================================================
# EVENT SPECIFICATION
# ============================================================

EVENT_PROPERTIES = {
    "app_opened": ["entry_point", "launch_type"],
    "signup_started": ["signup_method", "signup_source"],
    "signup_completed": ["signup_method", "signup_source"],
    "otp_requested": ["communication_channel", "attempt_number"],
    "otp_verified": ["communication_channel", "duration_seconds"],
    "onboarding_started": ["entry_point"],
    "onboarding_step_viewed": ["onboarding_step_name", "onboarding_step_number"],
    "onboarding_step_completed": ["onboarding_step_name", "onboarding_step_number", "onboarding_completed_fields", "duration_seconds"],
    "permissions_prompted": ["permission_type"],
    "permission_granted": ["permission_type"],
    "screen_viewed": ["screen_name"],
    "jar_list_viewed": ["jar_filter_applied"],
    "jar_creation_started": ["entry_point"],
    "jar_created": ["jar_id", "jar_type", "goal_target_range", "monthly_limit_range"],
    "jar_monthly_limit_updated": ["jar_id", "jar_type", "previous_limit_range", "new_limit_range"],
    "jar_goal_target_updated": ["jar_id", "jar_type", "previous_target_range", "new_target_range"],
    "jar_paused": ["jar_id", "jar_type", "pause_reason"],
    "jar_completed": ["jar_id", "jar_type", "achieved_amount_range"],
    "tracker_viewed": ["tracker_category_selected", "tracker_period_selected"],
    "entry_initiated": ["account_type", "entry_type"],
    "entry_completed": ["entry_id", "amount_range", "account_type", "entry_type", "entry_category"],
    "recurring_payment_added": ["recurring_payment_category", "recurring_payment_frequency", "amount_range", "payment_method", "variability_type"],
    "source_account_added": ["account_type"],
    "notification_received": ["notification_id", "notification_type", "delivery_channel"],
    "notification_opened": ["notification_id", "notification_type", "destination_screen"],
    "reminder_opted_in": ["reminder_channel", "reminder_type"],
    "reminder_opted_out": ["reminder_channel", "reminder_type"],
    "account_data_downloaded": ["download_format", "data_scope"],
    "app_backgrounded": ["session_duration_seconds"],
    "app_crashed": ["crash_type", "screen_name"]
}

# ============================================================
# PROPERTY VALUE OPTIONS
# ============================================================

PROPERTY_VALUES = {
    "entry_point": ["app_icon", "app_resume", "push_notification", "deep_link", "external_link"],
    "launch_type": ["cold_start", "warm_start", "foreground_resume"],
    "signup_method": ["phone", "email"],
    "signup_source": ["organic", "referral", "search_ad", "paid_social", "affiliate", "web-to-app", "other"],
    "permission_type": ["notification", "camera", "microphone"],
    "screen_name": ["home", "profile", "jar", "tracker"],
    "jar_filter_applied": ["all", "active", "completed", "paused"],
    "jar_type": ["emergency", "travel", "wedding", "shopping", "vehicle", "home", "gadget", "appliance", "custom"],
    "goal_target_range": ["0_5000", "5000_10000", "10000_25000", "25000_50000", "50000_100000", "100000+"],
    "monthly_limit_range": ["0_1000", "1000_5000", "5000_10000", "10000_25000", "25000_50000", "50000+"],
    "previous_limit_range": ["0_1000", "1000_5000", "5000_10000", "10000_25000", "25000_50000", "50000+"],
    "new_limit_range": ["0_1000", "1000_5000", "5000_10000", "10000_25000", "25000_50000", "50000+"],
    "previous_target_range": ["0_5000", "5000_10000", "10000_25000", "25000_50000", "50000_100000", "100000+"],
    "new_target_range": ["0_5000", "5000_10000", "10000_25000", "25000_50000", "50000_100000", "100000+"],
    "pause_reason": ["temporary", "goal_changed", "financial_constraint", "other"],
    "achieved_amount_range": ["0_5000", "5000_10000", "10000_25000", "25000_50000", "50000_100000", "100000+"],
    "tracker_category_selected": ["everything", "income", "expense", "saving"],
    "tracker_period_selected": ["day", "week", "month", "year", "all", "custom"],
    "account_type": ["bank_account", "credit_card", "wallet", "cash"],
    "entry_type": ["income", "expense", "saving"],
    "amount_range": ["0_500", "500_1000", "1000_5000", "5000_10000", "10000+"],
    "recurring_payment_category": ["bills", "subscriptions"],
    "recurring_payment_frequency": ["monthly", "yearly", "flexible"],
    "payment_method": ["autopay", "manual"],
    "variability_type": ["fixed", "variable"],
    "notification_type": ["goal_reminder", "entry_reminder", "monthly_summary"],
    "delivery_channel": ["push", "in_app"],
    "reminder_channel": ["push", "sms", "email"],
    "reminder_type": ["daily", "weekly", "monthly"],
    "download_format": ["csv", "json"],
    "data_scope": ["transactions", "jars", "all_account_data"],
    "crash_type": ["network_error", "memory_error", "unexpected_exception"]
}

# ============================================================
# HELPER FUNCTIONS
# ============================================================

rows = []

def generate_id(prefix):

    return f"{prefix}_{uuid.uuid4().hex[:10]}"

def random_timestamp(start, end):

    return start + timedelta(seconds=random.randint(0, int((end - start).total_seconds())))

def add_event(user, session, event_name, properties=None):

    if properties is None:
        properties = {}

    expected = set(EVENT_PROPERTIES[event_name])
    supplied = set(properties.keys())
    if expected != supplied:
        raise ValueError(f"Property mismatch for {event_name}. Expected {expected}, received {supplied}")

    if event_name == "app_backgrounded":
        session["clock"] = (session["start"] + timedelta(seconds=properties["session_duration_seconds"]))
    else:
        session["clock"] += timedelta(seconds=random.randint(5, 90))

    row = {
        "user_id": user["user_id"],
        "session_id": session["session_id"],
        "event_id": generate_id("event"),
        "event_timestamp": session["clock"],
        "event_name": event_name,
        "platform": user["platform"],
        "app_version": user["app_version"],
        "location": user["location"],
        "event_properties": json.dumps(properties, ensure_ascii=False)
    }

    rows.append(row)

    return row

def make_session(user_number, session_number, session_date):

    start = session_date.replace(hour=random.randint(8, 23), minute=random.randint(0, 59), second=random.randint(0, 59))

    return {
        "session_id": f"session_{uuid.uuid4().hex[:8]}_{user_number:04d}_{session_number:03d}",
        "start": start,
        "clock": start
    }

def get_range(property_name):

    return random.choice(PROPERTY_VALUES[property_name])

# ============================================================
# SIGNUP JOURNEY
# ============================================================

def run_signup_journey(user, session):

    signup_method = get_range("signup_method")
    signup_source = get_range("signup_source")

    if random.random() > 0.90:
        return False

    add_event(
        user, session, "signup_started",
        {
            "signup_method": signup_method,
            "signup_source": signup_source
        }
    )

    max_attempts = random.randint(1, 3)

    for attempt in range(1, max_attempts + 1):

        channel = "sms" if signup_method == "phone" else "email"

        add_event(
            user, session, "otp_requested",
            {
                "communication_channel": channel,
                "attempt_number": attempt
            }
        )

        if random.random() < 0.88:

            add_event(
                user, session, "otp_verified",
                {
                    "communication_channel": channel,
                    "duration_seconds": random.randint(5, 60)
                }
            )

            add_event(
                user, session, "signup_completed",
                {
                    "signup_method": signup_method,
                    "signup_source": signup_source
                }
            )

            user["registered"] = True

            return True

    return False

# ============================================================
# ONBOARDING JOURNEY
# ============================================================

def run_onboarding(user, session):

    if user["onboarding_completed"]:
        return

    if not user["onboarding_started"]:

        add_event(
            user, session, "onboarding_started",
            {
                "entry_point": get_range("entry_point")
            }
        )

        user["onboarding_started"] = True

    steps = [
        "welcome_screen",
        "setup_screen",
        "walkthrough_tour",
        "personalization_screen",
        "permission_prompt"
    ]

    STEP_FIELDS = {
        "setup_screen": ["name", "age"],
        "personalization_screen": ["monthly_income", "saving_goal"]
    }

    FIELD_COMPLETION_PROBABILITY = {
        "name": 0.95,
        "age": 0.90,
        "monthly_income": 0.70,
        "saving_goal": 0.85
    }

    for step_number in range(user["onboarding_progress"] + 1, len(steps) + 1):

        step_name = steps[step_number - 1]

        add_event(
            user, session, "onboarding_step_viewed",
            {
                "onboarding_step_name": step_name,
                "onboarding_step_number": step_number
            }
        )

        if random.random() > 0.88:
            break

        completed_fields = [field for field in STEP_FIELDS.get(step_name, []) if random.random() < FIELD_COMPLETION_PROBABILITY[field]]

        add_event(
            user, session, "onboarding_step_completed",
            {
                "onboarding_step_name": step_name,
                "onboarding_step_number": step_number,
                "onboarding_completed_fields": completed_fields,
                "duration_seconds": random.randint(10, 120)
            }
        )

        user["onboarding_progress"] = step_number

        if step_name == "permission_prompt":

            permissions = PROPERTY_VALUES["permission_type"]

            for permission in permissions:

                add_event(
                    user, session, "permissions_prompted",
                    {
                        "permission_type": permission
                    }
                )

                if random.random() < 0.75:

                    add_event(
                        user, session, "permission_granted",
                        {
                            "permission_type": permission
                        }
                    )

    if user["onboarding_progress"] == len(steps):
        user["onboarding_completed"] = True

# ============================================================
# JAR JOURNEY
# ============================================================

def create_jar(user, session):

    jar_id = generate_id("jar")

    jar = {
        "jar_id": jar_id,
        "jar_type": get_range("jar_type"),
        "goal_target_range": get_range("goal_target_range"),
        "monthly_limit_range": get_range("monthly_limit_range"),
        "status": "active"
    }

    add_event(
        user, session, "jar_creation_started",
        {
            "entry_point": get_range("entry_point")
        }
    )

    add_event(
        user, session, "jar_created",
        {
            "jar_id": jar["jar_id"],
            "jar_type": jar["jar_type"],
            "goal_target_range": jar["goal_target_range"],
            "monthly_limit_range": jar["monthly_limit_range"]
        }
    )

    user["jars"].append(jar)

def interact_with_jar(user, session):

    if not user["jars"]:
        return

    jar = random.choice(user["jars"])

    if jar["status"] != "active":
        return

    action = random.random()

    if action < 0.35:

        previous = jar["monthly_limit_range"]
        new_value = get_range("new_limit_range")

        add_event(
            user, session, "jar_monthly_limit_updated",
            {
                "jar_id": jar["jar_id"],
                "jar_type": jar["jar_type"],
                "previous_limit_range": previous,
                "new_limit_range": new_value
            }
        )

        jar["monthly_limit_range"] = new_value

    elif action < 0.65:

        previous = jar["goal_target_range"]
        new_value = get_range("new_target_range")

        add_event(
            user, session, "jar_goal_target_updated",
            {
                "jar_id": jar["jar_id"],
                "jar_type": jar["jar_type"],
                "previous_target_range": previous,
                "new_target_range": new_value
            }
        )

        jar["goal_target_range"] = new_value

    elif action < 0.80:

        add_event(
            user, session, "jar_paused",
            {
                "jar_id": jar["jar_id"],
                "jar_type": jar["jar_type"],
                "pause_reason": get_range("pause_reason")
            }
        )

        jar["status"] = "paused"

    elif action < 0.90:

        add_event(
            user, session, "jar_completed",
            {
                "jar_id": jar["jar_id"],
                "jar_type": jar["jar_type"],
                "achieved_amount_range": get_range("achieved_amount_range")
            }
        )

        jar["status"] = "completed"

# ============================================================
# FINANCIAL ACTIVITY JOURNEY
# ============================================================

def add_financial_entry(user, session):

    account_type = get_range("account_type")
    entry_type = get_range("entry_type")

    add_event(
        user, session, "entry_initiated",
        {
            "account_type": account_type,
            "entry_type": entry_type
        }
    )

    ENTRY_CATEGORIES = {
        "income": [
            "salary", "bonus", "freelance",
            "interest_income", "rental_income", "investment_dividends",
            "business", "sale", "other"
        ],
        "expense": [
            "food", "childcare", "education",
            "entertainment", "healthcare", "insurance",
            "personal_care", "subscriptions", "utilities",
            "transport", "housing", "shopping", 
            "travel", "electronics_appliances", "fitness_wellness",
            "gift", "loan_emi", "other"
        ],
        "saving": [
            "emergency", "investment", "other"
        ]
    }

    if random.random() < 0.85:

        add_event(
            user, session, "entry_completed",
            {
                "entry_id": generate_id("entry"),
                "amount_range": get_range("amount_range"),
                "account_type": account_type,
                "entry_type": entry_type,
                "entry_category": random.choice(ENTRY_CATEGORIES[entry_type])
            }
        )

def add_recurring_payment(user, session):

    add_event(
        user, session, "recurring_payment_added",
        {
            "recurring_payment_category": get_range("recurring_payment_category"),
            "recurring_payment_frequency": get_range("recurring_payment_frequency"),
            "amount_range": get_range("amount_range"),
            "payment_method": get_range("payment_method"),
            "variability_type": get_range("variability_type")
        }
    )

# ============================================================
# NOTIFICATION JOURNEY
# ============================================================

def send_notification(user, session):

    notification_id = generate_id("notification")
    notification_type = get_range("notification_type")

    add_event(
        user, session, "notification_received",
        {
            "notification_id": notification_id,
            "notification_type": notification_type,
            "delivery_channel": get_range("delivery_channel")
        }
    )

    NOTIFICATION_DESTINATIONS = {
        "goal_reminder": ["jar"],
        "entry_reminder": ["tracker"],
        "monthly_summary": ["home", "profile"]
    }

    if random.random() < 0.45:

        add_event(
            user, session, "notification_opened",
            {
                "notification_id": notification_id,
                "notification_type": notification_type,
                "destination_screen": random.choice(NOTIFICATION_DESTINATIONS[notification_type])
            }
        )

# ============================================================
# REGISTERED USER SESSION
# ============================================================

def run_product_session(user, session):

    if not user["onboarding_completed"]:
        run_onboarding(user, session)

    if not user["onboarding_completed"]:
        return

    add_event(
        user, session, "screen_viewed",
        {"screen_name": "home"}
    )

    if random.random() < 0.65:

        add_event(
            user, session, "screen_viewed",
            {"screen_name": "jar"}
        )

        add_event(
            user, session, "jar_list_viewed",
            {"jar_filter_applied": get_range("jar_filter_applied")}
        )

    if len(user["jars"]) == 0:

        if random.random() < 0.65:
            create_jar(user, session)

    elif random.random() < 0.15:
        create_jar(user, session)

    if user["jars"] and random.random() < 0.45:
        interact_with_jar(user, session)

    if random.random() < 0.55:

        add_event(
            user, session, "screen_viewed",
            {"screen_name": "tracker"}
        )

        add_event(
            user, session, "tracker_viewed",
            {
                "tracker_category_selected": get_range("tracker_category_selected"),
                "tracker_period_selected": get_range("tracker_period_selected")
            }
        )

    if not user["source_account_added"]:

        if random.random() < 0.35:

            add_event(
                user, session, "source_account_added",
                {"account_type": get_range("account_type")}
            )

            user["source_account_added"] = True

    if random.random() < 0.65:
        add_financial_entry(user, session)

    if random.random() < 0.12:
        add_recurring_payment(user, session)

    if not user["reminder_preference"]:

        if random.random() < 0.20:

            add_event(
                user, session, "reminder_opted_in",
                {
                    "reminder_channel": get_range("reminder_channel"),
                    "reminder_type": get_range("reminder_type")
                }
            )

            user["reminder_preference"] = "opted_in"

    elif user["reminder_preference"] == "opted_in":

        if random.random() < 0.04:

            add_event(
                user, session, "reminder_opted_out",
                {
                    "reminder_channel": get_range("reminder_channel"),
                    "reminder_type": get_range("reminder_type")
                }
            )

            user["reminder_preference"] = "opted_out"

    if random.random() < 0.30:
        send_notification(user, session)

    if random.random() < 0.03:

        add_event(
            user, session, "screen_viewed",
            {"screen_name": "profile"}
        )

        add_event(
            user, session, "account_data_downloaded",
            {
                "download_format": get_range("download_format"),
                "data_scope": get_range("data_scope")
            }
        )

# ============================================================
# GENERATE USER JOURNEYS
# ============================================================

for user_number in range(1, 101):

    platforms = ["Android", "iOS"]
    app_versions = ["1.0.0", "1.0.1", "1.0.2", "1.0.3", "1.0.4", "1.0.5"]
    locations = ["Bengaluru", "Mumbai", "Delhi", "Kolkata", "Pune", "Hyderabad", "Chennai"]

    user = {
        "user_id": f"user_{user_number:04d}",
        "platform": random.choice(platforms),
        "app_version": random.choice(app_versions),
        "location": random.choice(locations),

        "registered": False,
        "onboarding_started": False,
        "onboarding_completed": False,
        "onboarding_progress": 0,

        "jars": [],
        "source_account_added": False,
        "reminder_preference": None
    }

    first_date = random_timestamp(START_DATE, END_DATE - timedelta(days=30))

    number_of_sessions = random.randint(2, 10)

    current_date = first_date

    for session_number in range(1, number_of_sessions + 1):

        if current_date > END_DATE:
            break

        session = make_session(user_number, session_number, current_date)

        if session_number == 1:
            launch_type = "cold_start"
            entry_point = "app_icon"
        else:
            launch_type = get_range("launch_type")
            entry_point = ("app_resume" if launch_type == "foreground_resume" else get_range("entry_point"))

        add_event(
            user, session, "app_opened",
            {
                "entry_point": entry_point,
                "launch_type": launch_type
            }
        )

        if not user["registered"]:
            run_signup_journey(user, session)

        if user["registered"]:
            run_product_session(user, session)

        crashed = random.random() < 0.015

        if crashed:

            add_event(
                user, session, "app_crashed",
                {
                    "crash_type": get_range("crash_type"),
                    "screen_name": get_range("screen_name")
                }
            )

        else:
            elapsed = int((session["clock"] - session["start"]).total_seconds())

            duration = elapsed + random.randint(10, 300)

            session_end = session["start"] + timedelta(seconds=duration)
            if session_end <= END_DATE:
                session["clock"] = session_end

                add_event(
                    user, session, "app_backgrounded",
                    {
                        "session_duration_seconds": duration
                    }
                )

        current_date = current_date + timedelta(days=random.randint(1, 12))

# ============================================================
# CREATE DATAFRAME
# ============================================================

columns = [
    "event_timestamp",
    "event_id",
    "user_id",
    "session_id",
    "event_name",
    "platform",
    "app_version",
    "location",
    "event_properties"
]

event_log = pd.DataFrame(rows, columns=columns)

# ============================================================
# VALIDATION
# ============================================================

assert event_log["event_timestamp"].between(START_DATE, END_DATE).all()

for _, row in event_log.iterrows():

    properties = json.loads(row["event_properties"])

    expected = set(EVENT_PROPERTIES[row["event_name"]])

    assert set(properties.keys()) == expected, (f"Invalid properties in {row['event_name']}")

assert event_log["event_id"].is_unique

session_user_counts = (event_log.groupby("session_id")["user_id"].nunique())

assert (session_user_counts == 1).all()

for session_id, group in event_log.groupby("session_id"):

    timestamps = group["event_timestamp"].tolist()

    assert timestamps == sorted(timestamps), (f"Events are not chronological in {session_id}")

# ============================================================
# EXPORT TO CSV
# ============================================================

event_log = event_log.sort_values(by=["event_timestamp"]).reset_index(drop=True)
event_log["event_timestamp"] = event_log["event_timestamp"].dt.strftime("%d-%m-%Y %H:%M:%S")

event_log.to_csv(OUTPUT_FILE, index=False)

# ============================================================
# SUMMARY
# ============================================================

print("\nEVENT LOG GENERATED")
print("-----------------------------------")

print(f"Unique users: {event_log['user_id'].nunique():,}")
print(f"Unique sessions: {event_log['session_id'].nunique():,}")
print(f"Total events: {len(event_log):,}")

print("\nEvent Summary:")
print(event_log["event_name"].value_counts().sort_index().reset_index().to_string(index=False))

print("\nSaved file:", OUTPUT_FILE)
