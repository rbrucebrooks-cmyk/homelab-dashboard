# Project: Home Lab Dashboard Generator

I need you to build a Python application that generates a static HTML dashboard for my home lab.

## Project Requirements

1.  **Language:** Python 3
2.  **Dependencies:**
    * `jinja2` (for templating)
    * `mysql-connector-python` (for database connectivity)
3.  **Output:** A single `index.html` file in the root directory.

## File Structure

Please create the following file structure:

* `main.py`: The entry point script.
* `config.py`: Contains the configuration data (links and database credentials).
* `templates/dashboard.html`: The Jinja2 HTML template.
* `requirements.txt`: List of python dependencies.
* `create_user.sql`: A helper file containing the SQL command to create the dashboard user.

## Detailed Specifications

### 1. Data Configuration (`config.py`)
**Links:**
Define a list of dictionaries for my services with `name`, `url`, and `icon` (FontAwesome class):
* UniFi Dream Machine: https://192.168.10.1 (Icon: fa-network-wired)
* Home Assistant: http://192.168.60.5:8123 (Icon: fa-home)
* OpenWebUI: http://192.168.86.48:8080 (Icon: fa-comments)
* Proxmox: http://192.168.86.98:8006 (Icon: fa-server)
* n8n Automation: https://n8nvm.tail517d56.ts.net (Icon: fa-bolt)
* Immich: https://immich-server.tail517d56.ts.net (Icon: fa-images)
* Paperless: https://pageless.tail517d56.ts.net/ (Icon: fa-file-lines)

**Database Config:**
Add variables for database connection:
* Host: `mysql.tail517d56.ts.net`
* Database: `n8n_logs`
* User: (Placeholder variable)
* Password: (Placeholder variable)

### 2. Logic (`main.py`)
* Import config.
* **Database Connection:** Connect to the MariaDB instance.
* **Fetch Service Status (Logic):**
    * The dashboard should default all services to "UP" (Green).
    * Query the `application_incidents` table for *active* incidents (rows where `end_time` is NULL).
    * Match the `app_name` from the database to the `name` in `config.py`.
    * If a match is found, mark that service as "DOWN" (Red) and display the `status` text from the DB.
* **Fetch PVE Metrics:**
    * Query the `homelab_metrics` table for the single most recent record (Order by `timestamp` DESC Limit 1).
    * Extract: `pve_cpu`, `pve_ram`, `pve2_cpu`, `pve2_ram`, `local_tn_usage`, `remote_tn_usage`.
* **Rendering:**
    * Pass the service list (with computed status) and the latest metrics to the Jinja2 template.
    * Render `templates/dashboard.html` and write to `index.html`.

### 3. Frontend (`templates/dashboard.html`)
* Use a clean, modern CSS style (cards, shadow, rounded corners).
* **Left Column:** A vertical list of the links defined in config.
    * **Status Indicator:** Next to each link, show a small Green dot (UP) or Red dot (DOWN) based on the incident logic.
* **Right Column:**
    * **Server Performance Card:** Display a grid of progress bars/gauges for:
        * PVE Node 1: CPU (`pve_cpu`), RAM (`pve_ram`)
        * PVE Node 2: CPU (`pve2_cpu`), RAM (`pve2_ram`)
    * **Storage Health Card:** Display usage bars for:
        * Local TrueNAS: `local_tn_usage`
        * Remote TrueNAS: `remote_tn_usage`
* Add a "Last Updated" timestamp in the footer.

### 4. SQL Helper (`create_user.sql`)
* Provide a SQL file with the command to create a read-only user named `dashboard_user` with access to the `n8n_logs` database.