from datetime import datetime, timezone
import mysql.connector
from flask import Flask, render_template

from config import SERVICES, DB_HOST, DB_DATABASE, DB_USER, DB_PASSWORD

app = Flask(__name__)


def get_db_connection():
    """Establishes a connection to the database."""
    try:
        conn = mysql.connector.connect(
            host=DB_HOST,
            database=DB_DATABASE,
            user=DB_USER,
            password=DB_PASSWORD
        )
        return conn
    except mysql.connector.Error as e:
        print(f"Error connecting to MariaDB Platform: {e}")
        return None


def get_service_status():
    """Returns the list of services from config."""
    return SERVICES


def get_application_incidents(conn):
    """Fetches application incidents from the database."""
    if not conn:
        return []
    try:
        cursor = conn.cursor(dictionary=True)
        query = """
            SELECT t1.*
            FROM application_incidents t1
            INNER JOIN (
                SELECT app_name, MAX(start_time) AS max_start_time
                FROM application_incidents
                GROUP BY app_name
            ) t2 ON t1.app_name = t2.app_name AND t1.start_time = t2.max_start_time
            ORDER BY t1.start_time DESC
        """
        cursor.execute(query)
        incidents = cursor.fetchall()
        # Convert start_time and end_time to timezone-aware datetime objects
        for incident in incidents:
            incident['start_time'] = incident['start_time'].replace(tzinfo=timezone.utc)
            if incident['end_time']:
                incident['end_time'] = incident['end_time'].replace(tzinfo=timezone.utc)
        return incidents
    except mysql.connector.Error as e:
        print(f"Error fetching application incidents: {e}")
        return []
    finally:
        cursor.close()


def get_pve_metrics(conn):
    """Fetches the latest PVE metrics from the database."""
    if not conn:
        return {}  # Return empty dict if no connection
    try:
        cursor = conn.cursor(dictionary=True)
        query = "SELECT * FROM homelab_metrics ORDER BY timestamp DESC LIMIT 1"
        cursor.execute(query)
        latest_metrics = cursor.fetchone()
        return latest_metrics
    except mysql.connector.Error as e:
        print(f"Error fetching PVE metrics: {e}")
        return {}
    finally:
        cursor.close()


@app.route("/")
def dashboard():
    conn = get_db_connection()

    services = get_service_status()
    incidents = get_application_incidents(conn)
    metrics = get_pve_metrics(conn)
    last_updated = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    for incident in incidents:
        start_time_dt = incident['start_time']
        if incident['end_time']:
            incident['end_time'] = incident['end_time'].astimezone().strftime("%Y-%m-%d %H:%M:%S")
        else:
            # If end_time is NULL, calculate duration in minutes
            duration = datetime.now(timezone.utc) - start_time_dt
            incident['duration_minutes'] = int(duration.total_seconds() / 60)
        incident['start_time'] = start_time_dt.astimezone().strftime("%Y-%m-%d %H:%M:%S")

    # Close the database connection
    if conn and conn.is_connected():
        conn.close()

    return render_template(
        "dashboard.html",
        services=services,
        incidents=incidents,
        metrics=metrics,
        last_updated=last_updated,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
