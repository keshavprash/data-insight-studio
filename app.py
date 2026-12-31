from flask import Flask, request, jsonify, send_from_directory
import pandas as pd
from io import BytesIO

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024

@app.get('/')
def home():
    return send_from_directory('.', 'index.html')

@app.post('/api/analyze')
def analyze():
    upload = request.files.get('file')
    if not upload or not upload.filename.lower().endswith('.csv'):
        return jsonify(error='Choose a CSV file.'), 400
    try:
        df = pd.read_csv(BytesIO(upload.read()))
        if df.empty or len(df.columns) == 0:
            return jsonify(error='CSV is empty.'), 400
        if len(df) > 100000:
            return jsonify(error='Limit is 100,000 rows.'), 400
        numeric = df.select_dtypes(include='number')
        columns = [{'name': str(c), 'type': str(df[c].dtype), 'missing': int(df[c].isna().sum()), 'unique': int(df[c].nunique())} for c in df.columns]
        stats = {str(c): {'mean': round(float(numeric[c].mean()), 3) if numeric[c].notna().any() else None, 'min': round(float(numeric[c].min()), 3) if numeric[c].notna().any() else None, 'max': round(float(numeric[c].max()), 3) if numeric[c].notna().any() else None} for c in numeric.columns}
        chart = {'labels': [], 'values': [], 'title': ''}
        if len(numeric.columns):
            col = numeric.columns[0]
            chart = {'labels': [str(x) for x in range(1, min(len(df), 20)+1)], 'values': [None if pd.isna(x) else float(x) for x in df[col].head(20)], 'title': str(col) + ' (first 20 rows)'}
        return jsonify(rows=len(df), columns=columns, stats=stats, preview=df.head(10).fillna('').astype(str).to_dict(orient='records'), chart=chart)
    except (ValueError, pd.errors.ParserError, UnicodeDecodeError) as exc:
        return jsonify(error='Could not parse CSV: ' + str(exc)), 400

if __name__ == '__main__':
    app.run(debug=True)
