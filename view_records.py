import sqlite3
import csv
import io
from flask import Flask, render_template, Response, request, url_for

app = Flask(__name__)

@app.route('/view-records')
def view_records():
    # Retrieve pagination parameters from the URL (defaults: 50 records per page; page 1)
    per_page = request.args.get('per_page', default=50, type=int)
    page = request.args.get('page', default=1, type=int)
    offset = (page - 1) * per_page

    # Retrieve sorting parameters; default sort is by created_at in descending order.
    sort_by = request.args.get('sort_by', default='created_at')
    order = request.args.get('order', default='desc').lower()

    # Allow only specific columns to be used for ordering.
    allowed_sort = ['id', 'created_at']
    if sort_by not in allowed_sort:
        sort_by = 'created_at'
    if order not in ['asc', 'desc']:
        order = 'desc'
    
    conn = sqlite3.connect('smile_mentor.db')
    cursor = conn.cursor()
    
    # Get the total count of records for pagination.
    cursor.execute("SELECT COUNT(*) FROM profiles")
    total_count = cursor.fetchone()[0]
    total_pages = (total_count + per_page - 1) // per_page  # Ceiling division

    # Use the chosen sort_by and order in the query.
    query = f"SELECT * FROM profiles ORDER BY {sort_by} {order.upper()} LIMIT ? OFFSET ?"
    cursor.execute(query, (per_page, offset))
    records = cursor.fetchall()
    conn.close()
    
    return render_template(
        'records.html',
        records=records,
        page=page,
        per_page=per_page,
        total_pages=total_pages,
        total_count=total_count,
        sort_by=sort_by,
        order=order
    )

@app.route('/download-records')
def download_records():
    conn = sqlite3.connect('smile_mentor.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM profiles")
    records = cursor.fetchall()

    output = io.StringIO()  # Use StringIO for text CSV handling
    writer = csv.writer(output)
    writer.writerow([description[0] for description in cursor.description])  # Column headers
    writer.writerows(records)  # Data rows
    conn.close()
    output.seek(0)

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment;filename=smile_mentor_records.csv"}
    )

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5002, debug=True)
