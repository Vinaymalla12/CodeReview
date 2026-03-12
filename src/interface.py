import os
import json
from datetime import datetime
from typing import Dict

# Import from the same directory
from code_evaluator import CodeEvaluator

class CodeEvaluationInterface:
    def __init__(self):
        self.evaluator = CodeEvaluator()
        self.standard_codes = {}
        self.evaluation_history = []
        
    def add_standard_code(self, name: str, code: str):
        """Add standard code for comparison"""
        self.standard_codes[name] = code
        print(f"✅ Standard code '{name}' added successfully!")
    
    def save_evaluation(self, result: Dict, student_name: str = "Unknown"):
        """Save evaluation result to history"""
        evaluation_record = {
            'timestamp': datetime.now().isoformat(),
            'student_name': student_name,
            'marks': result['final_marks'],
            'similarity': result['similarity_scores']['overall_similarity']
        }
        self.evaluation_history.append(evaluation_record)
        
        # Save to file
        try:
            with open('evaluation_history.json', 'w') as f:
                json.dump(self.evaluation_history, f, indent=2)
        except Exception as e:
            print(f"⚠️ Could not save evaluation history: {e}")
    
    def display_menu(self):
        """Display main menu"""
        print("\n" + "="*60)
        print("           AUTOMATED CODE EVALUATION SYSTEM")
        print("="*60)
        print("1. Add Standard Code")
        print("2. Evaluate Student Code (Text Input)")
        print("3. Evaluate Student Code (PDF Upload)")
        print("4. Evaluate Student Code (Speech Input)")
        print("5. View All Standard Codes")
        print("6. View Evaluation History")
        print("7. Quick Test Example")
        print("8. Exit")
        print("="*60)
    
    def add_standard_code_interface(self):
        """Interface for adding standard code"""
        name = input("Enter standard code name: ").strip()
        if not name:
            print("❌ Standard code name cannot be empty!")
            return
            
        print("Enter standard code (press Enter twice to finish):")
        
        code_lines = []
        empty_count = 0
        while True:
            try:
                line = input()
                if line.strip() == "":
                    empty_count += 1
                    if empty_count >= 2 and len(code_lines) > 0:
                        break
                else:
                    empty_count = 0
                    code_lines.append(line)
            except EOFError:
                break
            except KeyboardInterrupt:
                print("\n⏹️ Input cancelled.")
                return
        
        code = "\n".join(code_lines)
        if code.strip():
            self.add_standard_code(name, code)
        else:
            print("❌ No code provided!")
    
    def evaluate_code_interface(self):
        """Interface for evaluating student code"""
        if not self.standard_codes:
            print("❌ No standard codes available. Please add standard codes first.")
            return
        
        print("Available standard codes:")
        for i, name in enumerate(self.standard_codes.keys(), 1):
            print(f"{i}. {name}")
        
        try:
            choice = int(input("Select standard code (number): ")) - 1
            standard_name = list(self.standard_codes.keys())[choice]
            standard_code = self.standard_codes[standard_name]
        except (ValueError, IndexError):
            print("❌ Invalid selection!")
            return
        
        student_name = input("Enter student name (optional): ").strip() or "Unknown"
        print("Enter student code (press Enter twice to finish):")
        
        student_lines = []
        empty_count = 0
        while True:
            try:
                line = input()
                if line.strip() == "":
                    empty_count += 1
                    if empty_count >= 2 and len(student_lines) > 0:
                        break
                else:
                    empty_count = 0
                    student_lines.append(line)
            except EOFError:
                break
            except KeyboardInterrupt:
                print("\n⏹️ Input cancelled.")
                return
        
        student_code = "\n".join(student_lines)
        if not student_code.strip():
            print("❌ No student code provided!")
            return
        
        try:
            total_marks = input("Enter total marks (default 10): ").strip()
            total_marks = int(total_marks) if total_marks.isdigit() else 10
        except ValueError:
            total_marks = 10
        
        # Perform evaluation
        print("\n🔍 Evaluating code...")
        try:
            result = self.evaluator.comprehensive_evaluation(student_code, standard_code, total_marks)
            
            # Display results
            print("\n" + "="*80)
            print("EVALUATION RESULTS")
            print("="*80)
            print(result['detailed_feedback'])
            print("="*80)
            
            # Save evaluation
            self.save_evaluation(result, student_name)
        except Exception as e:
            print(f"❌ Evaluation failed: {e}")
    
    def pdf_input_interface(self):
        """Interface for PDF input"""
        if not self.standard_codes:
            print("❌ No standard codes available. Please add standard codes first.")
            return
        
        pdf_path = input("Enter PDF file path: ").strip()
        if not os.path.exists(pdf_path):
            print("❌ PDF file not found!")
            return
        
        student_code = self.evaluator.extract_code_from_pdf(pdf_path)
        print("Extracted code from PDF:")
        print("-" * 40)
        print(student_code)
        print("-" * 40)
        
        if "Error" in student_code or "No text" in student_code:
            print("❌ Failed to extract code from PDF")
            return
        
        self.continue_evaluation_with_code(student_code)
    
    def speech_input_interface(self):
        """Interface for speech input"""
        if not self.standard_codes:
            print("❌ No standard codes available. Please add standard codes first.")
            return
        
        print("🎤 Please speak the code clearly...")
        student_code = self.evaluator.speech_to_code()
        
        print("Recognized code:")
        print("-" * 40)
        print(student_code)
        print("-" * 40)
        
        if "Error" in student_code or "No speech" in student_code or "Could not understand" in student_code:
            print("❌ Speech recognition failed")
            return
        
        self.continue_evaluation_with_code(student_code)
    
    def continue_evaluation_with_code(self, student_code: str):
        """Continue evaluation with provided student code"""
        print("Available standard codes:")
        for i, name in enumerate(self.standard_codes.keys(), 1):
            print(f"{i}. {name}")
        
        try:
            choice = int(input("Select standard code (number): ")) - 1
            standard_name = list(self.standard_codes.keys())[choice]
            standard_code = self.standard_codes[standard_name]
        except (ValueError, IndexError):
            print("❌ Invalid selection!")
            return
        
        student_name = input("Enter student name (optional): ").strip() or "Unknown"
        try:
            total_marks = input("Enter total marks (default 10): ").strip()
            total_marks = int(total_marks) if total_marks.isdigit() else 10
        except ValueError:
            total_marks = 10
        
        print("\n🔍 Evaluating code...")
        try:
            result = self.evaluator.comprehensive_evaluation(student_code, standard_code, total_marks)
            
            print("\n" + "="*80)
            print("EVALUATION RESULTS")
            print("="*80)
            print(result['detailed_feedback'])
            print("="*80)
            
            self.save_evaluation(result, student_name)
        except Exception as e:
            print(f"❌ Evaluation failed: {e}")
    
    def view_standard_codes(self):
        """View all standard codes"""
        if not self.standard_codes:
            print("❌ No standard codes available.")
            return
        
        print("\nSTANDARD CODES:")
        print("="*50)
        for name, code in self.standard_codes.items():
            print(f"\n{name}:")
            print("-" * 30)
            print(code)
            print()
    
    def view_evaluation_history(self):
        """View evaluation history"""
        # Try to load from file first
        try:
            if os.path.exists('evaluation_history.json'):
                with open('evaluation_history.json', 'r') as f:
                    self.evaluation_history = json.load(f)
        except Exception as e:
            print(f"⚠️ Could not load evaluation history: {e}")
        
        if not self.evaluation_history:
            print("❌ No evaluation history available.")
            return
        
        print("\nEVALUATION HISTORY:")
        print("="*60)
        for i, record in enumerate(self.evaluation_history[-10:], 1):  # Show last 10
            print(f"{i}. {record['student_name']} - Marks: {record['marks']} - "
                  f"Similarity: {record['similarity']:.1%} - {record['timestamp'][:16]}")
    
    def quick_test(self):
        """Run a quick test example"""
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
        
        print("🧪 Running quick test...")
        try:
            result = self.evaluator.comprehensive_evaluation(student_code, standard_code, 10)
            
            print("\n" + "="*60)
            print("QUICK TEST RESULTS")
            print("="*60)
            print(f"✅ Marks: {result['final_marks']:.2f}/10")
            print(f"✅ Overall Similarity: {result['similarity_scores']['overall_similarity']:.1%}")
            print(f"✅ Evaluation Method: {result['evaluation_method']}")
            print("="*60)
        except Exception as e:
            print(f"❌ Quick test failed: {e}")
    
    def run(self):
        """Run the main interface"""
        print("🚀 Welcome to the Automated Code Evaluation System!")
        print("✅ System is ready with advanced semantic analysis!")
        
        # Add sample standard codes
        self._add_sample_codes()
        
        while True:
            self.display_menu()
            choice = input("Enter your choice (1-8): ").strip()
            
            if choice == '1':
                self.add_standard_code_interface()
            elif choice == '2':
                self.evaluate_code_interface()
            elif choice == '3':
                self.pdf_input_interface()
            elif choice == '4':
                self.speech_input_interface()
            elif choice == '5':
                self.view_standard_codes()
            elif choice == '6':
                self.view_evaluation_history()
            elif choice == '7':
                self.quick_test()
            elif choice == '8':
                print("👋 Thank you for using the Automated Code Evaluation System!")
                break
            else:
                print("❌ Invalid choice! Please try again.")
    
    def _add_sample_codes(self):
        """Add sample standard codes"""
        sample_codes = {
            "Factorial Function": """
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
""",
            "Calculate Average": """
def calculate_average(numbers):
    if not numbers:
        return 0
    return sum(numbers) / len(numbers)

def main():
    data = [1, 2, 3, 4, 5]
    avg = calculate_average(data)
    print(f"Average: {avg}")

if __name__ == "__main__":
    main()
""",
            "Fibonacci Sequence": """
def fibonacci(n):
    if n <= 0:
        return []
    elif n == 1:
        return [0]
    elif n == 2:
        return [0, 1]
    
    sequence = [0, 1]
    for i in range(2, n):
        sequence.append(sequence[i-1] + sequence[i-2])
    return sequence

def main():
    n = 10
    fib_sequence = fibonacci(n)
    print(f"First {n} Fibonacci numbers: {fib_sequence}")

if __name__ == "__main__":
    main()
"""
        }
        
        for name, code in sample_codes.items():
            self.add_standard_code(name, code)
        
        print("✅ Sample standard codes loaded!")

# For testing the interface directly
if __name__ == "__main__":
    interface = CodeEvaluationInterface()
    interface.run()