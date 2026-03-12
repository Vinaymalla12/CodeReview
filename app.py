from flask import Flask, render_template, request, jsonify, session, flash, redirect, url_for
import os
import json
from datetime import datetime
import sys

# Add src directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.join(current_dir, 'src')
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

from src.code_evaluator import CodeEvaluator

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Change this in production

# Initialize the code evaluator
evaluator = CodeEvaluator()

# In-memory storage (replace with database in production)
standard_codes = {}
evaluation_history = []

def load_data():
    """Load data from files if they exist"""
    global standard_codes, evaluation_history
    
    try:
        if os.path.exists('standard_codes.json'):
            with open('standard_codes.json', 'r') as f:
                standard_codes = json.load(f)
    except:
        standard_codes = {}
    
    try:
        if os.path.exists('evaluation_history.json'):
            with open('evaluation_history.json', 'r') as f:
                evaluation_history = json.load(f)
    except:
        evaluation_history = []

def save_data():
    """Save data to files"""
    try:
        with open('standard_codes.json', 'w') as f:
            json.dump(standard_codes, f, indent=2)
    except Exception as e:
        print(f"Error saving standard codes: {e}")
    
    try:
        with open('evaluation_history.json', 'w') as f:
            json.dump(evaluation_history, f, indent=2)
    except Exception as e:
        print(f"Error saving evaluation history: {e}")

# Load data on startup
load_data()

@app.route('/')
def index():
    """Home page"""
    stats = {
        'total_standards': len(standard_codes),
        'total_evaluations': len(evaluation_history),
        'recent_evaluations': evaluation_history[-5:] if evaluation_history else []
    }
    return render_template('index.html', stats=stats)

@app.route('/add_standard', methods=['GET', 'POST'])
def add_standard():
    """Add standard code"""
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        code = request.form.get('code', '').strip()
        
        if not name or not code:
            flash('❌ Both name and code are required!', 'error')
            return render_template('add_standard.html')
        
        if name in standard_codes:
            flash('⚠️ Standard code with this name already exists!', 'warning')
        else:
            standard_codes[name] = code
            save_data()
            flash('✅ Standard code added successfully!', 'success')
        
        return redirect(url_for('standards'))
    
    return render_template('add_standard.html')

@app.route('/evaluate', methods=['GET', 'POST'])
def evaluate():
    """Evaluate student code"""
    if request.method == 'POST':
        standard_name = request.form.get('standard_name')
        student_name = request.form.get('student_name', 'Anonymous').strip()
        student_code = request.form.get('student_code', '').strip()
        total_marks = request.form.get('total_marks', '10')
        
        if not standard_name or not student_code:
            flash('❌ Please select a standard code and provide student code!', 'error')
            return render_template('evaluate.html', standards=standard_codes.keys())
        
        if standard_name not in standard_codes:
            flash('❌ Selected standard code not found!', 'error')
            return render_template('evaluate.html', standards=standard_codes.keys())
        
        try:
            total_marks = int(total_marks)
        except ValueError:
            total_marks = 10
        
        # Perform evaluation
        standard_code = standard_codes[standard_name]
        result = evaluator.comprehensive_evaluation(student_code, standard_code, total_marks)
        
        # Add to history
        evaluation_record = {
            'id': len(evaluation_history) + 1,
            'timestamp': datetime.now().isoformat(),
            'student_name': student_name,
            'standard_name': standard_name,
            'marks': result['final_marks'],
            'similarity': result['similarity_scores']['overall_similarity'],
            'total_marks': total_marks
        }
        evaluation_history.append(evaluation_record)
        save_data()
        
        return render_template('results.html', result=result, student_name=student_name)
    
    return render_template('evaluate.html', standards=standard_codes.keys())

@app.route('/evaluate_pdf', methods=['POST'])
def evaluate_pdf():
    """Evaluate student code from PDF"""
    if 'pdf_file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    pdf_file = request.files['pdf_file']
    if pdf_file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not pdf_file.filename.lower().endswith('.pdf'):
        return jsonify({'error': 'File must be a PDF'}), 400
    
    try:
        # Save temporarily
        temp_path = f"temp_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        pdf_file.save(temp_path)
        
        # Extract code
        student_code = evaluator.extract_code_from_pdf(temp_path)
        
        # Clean up
        if os.path.exists(temp_path):
            os.remove(temp_path)
        
        return jsonify({'code': student_code})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/evaluate_speech', methods=['POST'])
def evaluate_speech():
    """Evaluate student code from speech"""
    try:
        student_code = evaluator.speech_to_code()
        return jsonify({'code': student_code})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/standards')
def standards():
    """View all standard codes"""
    return render_template('standards.html', standards=standard_codes)

@app.route('/history')
def history():
    """View evaluation history"""
    # Convert reversed iterator to list for template usage
    history_list = list(reversed(evaluation_history[-20:]))
    return render_template('history.html', history=history_list)

@app.route('/quick_test')
def quick_test():
    """Run quick test"""
    standard_code = """
def factorial(n):
    if n == 0:
        return 1
    else:
        return n * factorial(n-1)

def main():
    num = 5
    result = factorial(num)
    print(f"Factorial of {num} is {result}")

if __name__ == "__main__":
    main()
"""
    
    student_code = """
def fact(n):
    if n == 0:
        return 1
    else:
        return n * fact(n-1)

num = 5
ans = fact(num)
print("Factorial is", ans)
"""
    
    result = evaluator.comprehensive_evaluation(student_code, standard_code, 10)
    
    # Add to history
    evaluation_record = {
        'id': len(evaluation_history) + 1,
        'timestamp': datetime.now().isoformat(),
        'student_name': 'Quick Test',
        'standard_name': 'Factorial Function',
        'marks': result['final_marks'],
        'similarity': result['similarity_scores']['overall_similarity'],
        'total_marks': 10
    }
    evaluation_history.append(evaluation_record)
    save_data()
    
    return render_template('results.html', result=result, student_name='Quick Test')

@app.route('/api/evaluate', methods=['POST'])
def api_evaluate():
    """API endpoint for evaluation"""
    data = request.get_json()
    
    if not data or 'student_code' not in data or 'standard_code' not in data:
        return jsonify({'error': 'student_code and standard_code are required'}), 400
    
    student_code = data['student_code']
    standard_code = data['standard_code']
    total_marks = data.get('total_marks', 10)
    
    try:
        result = evaluator.comprehensive_evaluation(student_code, standard_code, total_marks)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)