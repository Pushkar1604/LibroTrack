from flask import Flask, request, jsonify, render_template
import mysql.connector
from config import get_db_connection
from datetime import datetime, timedelta

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

# Get all books
@app.route('/api/books', methods=['GET'])
def get_books():
    conn = get_db_connection()
    if conn is None:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute('''
            SELECT b.*, a.author_name, p.publisher_name 
            FROM Books b 
            JOIN Authors a ON b.author_id = a.author_id 
            JOIN Publishers p ON b.publisher_id = p.publisher_id
            ORDER BY b.title
        ''')
        books = cursor.fetchall()
        return jsonify(books)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        cursor.close()
        conn.close()

# Search books
@app.route('/api/books/search', methods=['GET'])
def search_books():
    query = request.args.get('q', '')
    conn = get_db_connection()
    if conn is None:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute('''
            SELECT b.*, a.author_name, p.publisher_name,
                CASE 
                    WHEN b.available_copies > 0 THEN 'Available'
                    ELSE 'Checked Out'
                END as availability_status
            FROM Books b 
            JOIN Authors a ON b.author_id = a.author_id 
            JOIN Publishers p ON b.publisher_id = p.publisher_id
            WHERE b.title LIKE %s OR a.author_name LIKE %s
            ORDER BY b.title
        ''', (f'%{query}%', f'%{query}%'))
        books = cursor.fetchall()
        return jsonify(books)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        cursor.close()
        conn.close()

# Get all members
@app.route('/api/members', methods=['GET'])
def get_members():
    conn = get_db_connection()
    if conn is None:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute('SELECT * FROM Members ORDER BY first_name, last_name')
        members = cursor.fetchall()
        return jsonify(members)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        cursor.close()
        conn.close()

# Checkout a book
@app.route('/api/loans/checkout', methods=['POST'])
def checkout_book():
    data = request.get_json()
    member_id = data.get('member_id')
    book_id = data.get('book_id')
    
    conn = get_db_connection()
    if conn is None:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = conn.cursor()
        
        # Check if book is available
        cursor.execute('SELECT available_copies FROM Books WHERE book_id = %s', (book_id,))
        result = cursor.fetchone()
        
        if not result or result[0] <= 0:
            return jsonify({'error': 'Book not available'}), 400
        
        # Start transaction
        conn.start_transaction()
        
        # Insert loan record
        loan_date = datetime.now().date()
        due_date = loan_date + timedelta(days=14)
        
        cursor.execute('''
            INSERT INTO Loans (member_id, book_id, loan_date, due_date) 
            VALUES (%s, %s, %s, %s)
        ''', (member_id, book_id, loan_date, due_date))
        
        # Update available copies
        cursor.execute('''
            UPDATE Books 
            SET available_copies = available_copies - 1 
            WHERE book_id = %s
        ''', (book_id,))
        
        conn.commit()
        return jsonify({'message': 'Book checked out successfully'})
        
    except Exception as e:
        conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        cursor.close()
        conn.close()

# Get overdue books
@app.route('/api/loans/overdue', methods=['GET'])
def get_overdue_books():
    conn = get_db_connection()
    if conn is None:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute('''
            SELECT 
                m.member_id,
                CONCAT(m.first_name, ' ', m.last_name) as member_name,
                m.email,
                b.title,
                l.loan_date,
                l.due_date,
                DATEDIFF(CURDATE(), l.due_date) as days_overdue,
                (DATEDIFF(CURDATE(), l.due_date) * 2) as calculated_fine
            FROM Loans l
            JOIN Members m ON l.member_id = m.member_id
            JOIN Books b ON l.book_id = b.book_id
            WHERE l.status = 'Active' 
            AND l.return_date IS NULL 
            AND CURDATE() > l.due_date
            ORDER BY days_overdue DESC
        ''')
        overdue_books = cursor.fetchall()
        return jsonify(overdue_books)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        cursor.close()
        conn.close()

# Get popular books
@app.route('/api/books/popular', methods=['GET'])
def get_popular_books():
    conn = get_db_connection()
    if conn is None:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute('''
            SELECT 
                b.book_id,
                b.title,
                a.author_name,
                COUNT(l.loan_id) as times_borrowed,
                b.available_copies
            FROM Books b
            JOIN Authors a ON b.author_id = a.author_id
            LEFT JOIN Loans l ON b.book_id = l.book_id
            GROUP BY b.book_id, b.title, a.author_name, b.available_copies
            ORDER BY times_borrowed DESC
            LIMIT 10
        ''')
        popular_books = cursor.fetchall()
        return jsonify(popular_books)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        cursor.close()
        conn.close()

if __name__ == '__main__':
    app.run(debug=True, port=5000)