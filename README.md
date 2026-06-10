# MediTrack 💊
### Laboratory Reagent Inventory Management System

A command-line inventory management system built for medical diagnostic laboratories. MediTrack helps lab administrators track reagent stock levels, monitor expiry dates, and generate usage reports, eliminating the manual spreadsheet tracking that leads to stockouts and expired reagents.

## 🩺 Problem Statement

Small diagnostic labs in Nigeria manage reagent inventory manually, through paper logs or basic spreadsheets. This leads to:
- Reagents expiring unnoticed
- Stock running out mid-procedure
- No visibility into consumption patterns
- Emergency restocking at higher costs

MediTrack solves this with a structured, database-backed system that automates alerts and reporting.

## ✅ Features

| # | Feature | Description |
|---|---|---|
| 1 | View Inventory | Display all reagents in a clean formatted table |
| 2 | Add Reagent | Add new reagent with full details and auto-calculated alert date |
| 3 | Update Stock | Record new supply arrivals and auto-update order date |
| 4 | Record Usage | Deduct stock with validation — prevents over-deduction |
| 5 | Expiry Alerts | Flag reagents expiring within 30 days |
| 6 | Alert Date Check | Show reagents that have passed their alert date |
| 7 | Reorder Alerts | Flag reagents below minimum stock level |
| 8 | Monthly Usage Report | Rank reagents by consumption rate — highest to lowest |
| 9 | Search | Find any reagent instantly by name |

## 🛠️ Tech Stack

- **Language:** Python 3
- **Database:** PostgreSQL
- **Libraries:** psycopg2, tabulate, python-dotenv
- **Tools:** Git, GitHub, VS Code

## 📁 Project Structure

project_meditrack/
├── meditrack.py        # Main application
├── .env                # Environment variables (not pushed to GitHub)
├── .gitignore          # Ignores .env file
├── requirements.txt    # Project dependencies
└── README.md           # Project documentation


## ⚙️ Setup & Installation

### 1. Clone the repository

git clone https://github.com/yourusername/meditrack.git
cd meditrack


### 2. Install dependencies

pip install -r requirements.txt


### 3. Create your `.env` file
Create a `.env` file in the project folder and add your PostgreSQL credentials:

DB_HOST=localhost
DB_NAME=meditrack
DB_USER=postgres
DB_PASSWORD=your_password_here

### 4. Create the database
Open pgAdmin and create a new database called `meditrack`

### 5. Run the application

python meditrack.py

## 📸 Sample Output

===== MediTrack =====
1. View Full Inventory
2. Add Reagent
3. Update Stock
4. Record Usage
5. Check Expiry Alerts
6. Check Alert Date
7. Check Reorder Alerts
8. View Monthly Usage Report
9. Search Item
10. Exit


## 👩‍💻 About the Developer

Built by **Angela Omaji** — a Data & AI professional transitioning from 4 years of healthcare operations into tech.

This project was inspired by real experience managing laboratory reagent inventory manually at a diagnostic lab and the frustration of stockouts and expired reagents that could have been prevented with better data tooling.

🔗 [LinkedIn](https://www.linkedin.com/in/angela-omaji)
📩 angelaomaji95@gmail.com