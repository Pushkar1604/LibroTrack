# LibroTrack - Library Management System

A comprehensive database-driven library management system built with MySQL, Flask, and vanilla JavaScript.

## Features

- **Book Management**: Add, search, and manage library books
- **Member Management**: Track library members and their status
- **Book Checkout**: Process book loans with due dates
- **Reports**: Generate popular books and overdue reports
- **Real-time Updates**: Live availability status and search

## Tech Stack

- **Backend**: Python Flask
- **Database**: MySQL
- **Frontend**: HTML, CSS, JavaScript
- **APIs**: RESTful API architecture

## Installation & Setup

### Prerequisites
- Python 3.8+
- MySQL Server
- pip (Python package manager)

### 1. Database Setup
```bash
# Login to MySQL
mysql -u root -p

# Run schema creation
source database/schema.sql

# Populate with sample data
source database/sample_data.sql
