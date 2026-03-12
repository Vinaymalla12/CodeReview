import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import TfidfVectorizer
import re
import ast
import astunparse
from typing import Dict, List, Tuple
import json
import speech_recognition as sr
from PyPDF2 import PdfReader
import warnings
warnings.filterwarnings('ignore')

class CodeEvaluator:
    def __init__(self):
        print("🚀 Initializing Enhanced Code Evaluation System...")
        
        # Initialize sentence transformer for semantic similarity
        print("📦 Loading semantic models...")
        try:
            self.semantic_model = SentenceTransformer('all-MiniLM-L6-v2')
            print("✅ Semantic model loaded successfully!")
        except Exception as e:
            print(f"❌ Semantic model loading failed: {e}")
            raise
        
        # Initialize speech recognizer
        self.recognizer = sr.Recognizer()
        
        # Programming language keywords for analysis
        self.python_keywords = {
            'def', 'class', 'if', 'else', 'elif', 'for', 'while', 'return', 
            'import', 'from', 'as', 'try', 'except', 'finally', 'with', 
            'lambda', 'pass', 'break', 'continue', 'global', 'nonlocal'
        }
        
        self.evaluation_criteria = {
            'correctness': 0.4,
            'structure': 0.3,
            'readability': 0.2,
            'efficiency': 0.1
        }
        
        print("✅ Code Evaluator initialized successfully!")
        
    def preprocess_code(self, code: str) -> str:
        """Clean and preprocess code while preserving structure"""
        if not code:
            return ""
        
        # Remove comments but keep basic structure
        code = re.sub(r'#.*', '', code)
        code = re.sub(r'""".*?"""', '', code, flags=re.DOTALL)
        code = re.sub(r"'''.*?'''", '', code, flags=re.DOTALL)
        
        # Normalize whitespace but keep line structure
        lines = code.split('\n')
        cleaned_lines = []
        for line in lines:
            line = line.strip()
            if line:  # Keep non-empty lines
                cleaned_lines.append(line)
        
        return '\n'.join(cleaned_lines)
    
    def analyze_structure(self, code: str) -> Dict:
        """Comprehensive code structure analysis"""
        structure_info = {
            'functions': [],
            'classes': [],
            'imports': [],
            'variables': [],
            'control_structures': 0,
            'lines_of_code': 0,
            'has_main': False,
            'has_docstrings': False,
            'error_handling': False,
            'syntax_errors': [],
            'complexity_score': 0
        }
        
        if not code.strip():
            return structure_info
            
        # Basic line analysis
        lines = [line.strip() for line in code.split('\n') if line.strip()]
        structure_info['lines_of_code'] = len(lines)
        
        # Check for main pattern
        structure_info['has_main'] = any('__main__' in line or 'main()' in line for line in lines)
        structure_info['has_docstrings'] = any('"""' in line or "'''" in line for line in lines)
        structure_info['error_handling'] = any('try:' in line or 'except' in line for line in lines)
        
        try:
            tree = ast.parse(code)
            
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    func_info = {
                        'name': node.name,
                        'args': len(node.args.args),
                        'has_return': any(isinstance(n, ast.Return) for n in ast.walk(node)),
                        'lineno': node.lineno
                    }
                    structure_info['functions'].append(func_info)
                    
                elif isinstance(node, ast.ClassDef):
                    structure_info['classes'].append(node.name)
                    
                elif isinstance(node, ast.Import):
                    for alias in node.names:
                        structure_info['imports'].append(f"import {alias.name}")
                        
                elif isinstance(node, ast.ImportFrom):
                    module = node.module or ""
                    for alias in node.names:
                        structure_info['imports'].append(f"from {module} import {alias.name}")
                        
                elif isinstance(node, ast.Assign):
                    for target in node.targets:
                        if isinstance(target, ast.Name):
                            structure_info['variables'].append(target.id)
                            
                elif isinstance(node, (ast.If, ast.For, ast.While)):
                    structure_info['control_structures'] += 1
                    structure_info['complexity_score'] += 1
                    
                elif isinstance(node, ast.Try):
                    structure_info['control_structures'] += 1
                    structure_info['complexity_score'] += 2
                    
        except SyntaxError as e:
            structure_info['syntax_errors'].append(f"Line {e.lineno}: {e.msg}")
        except Exception as e:
            structure_info['syntax_errors'].append(f"Analysis error: {str(e)}")
            
        return structure_info
    
    def calculate_similarity(self, student_code: str, standard_code: str) -> Dict[str, float]:
        """Calculate multiple similarity metrics"""
        if not student_code or not standard_code:
            return self._get_default_similarity()
            
        try:
            # Preprocess codes
            student_clean = self.preprocess_code(student_code)
            standard_clean = self.preprocess_code(standard_code)
            
            # 1. Semantic similarity
            student_embedding = self.semantic_model.encode([student_clean])
            standard_embedding = self.semantic_model.encode([standard_clean])
            semantic_similarity = cosine_similarity(student_embedding, standard_embedding)[0][0]
            
            # 2. TF-IDF similarity
            vectorizer = TfidfVectorizer().fit_transform([student_clean, standard_clean])
            tfidf_similarity = cosine_similarity(vectorizer[0], vectorizer[1])[0][0]
            
            # 3. Structure similarity
            student_struct = self.analyze_structure(student_code)
            standard_struct = self.analyze_structure(standard_code)
            structure_similarity = self.calculate_structure_similarity(student_struct, standard_struct)
            
            # 4. Keyword similarity
            keyword_similarity = self.calculate_keyword_similarity(student_code, standard_code)
            
            # 5. Logic flow similarity
            logic_similarity = self.calculate_logic_similarity(student_struct, standard_struct)
            
            # Weighted overall similarity
            overall_similarity = (
                semantic_similarity * 0.25 + 
                tfidf_similarity * 0.20 + 
                structure_similarity * 0.30 +
                keyword_similarity * 0.15 +
                logic_similarity * 0.10
            )
            
            return {
                'semantic_similarity': round(semantic_similarity, 4),
                'tfidf_similarity': round(tfidf_similarity, 4),
                'structure_similarity': round(structure_similarity, 4),
                'keyword_similarity': round(keyword_similarity, 4),
                'logic_similarity': round(logic_similarity, 4),
                'overall_similarity': round(overall_similarity, 4)
            }
        except Exception as e:
            print(f"Similarity calculation error: {e}")
            return self._get_default_similarity()
    
    def calculate_structure_similarity(self, student_struct: Dict, standard_struct: Dict) -> float:
        """Calculate structure similarity"""
        similarities = []
        
        # Function similarity
        student_funcs = [f['name'] for f in student_struct['functions']]
        standard_funcs = [f['name'] for f in standard_struct['functions']]
        func_sim = len(set(student_funcs) & set(standard_funcs)) / max(len(set(standard_funcs)), 1)
        similarities.append(func_sim)
        
        # Control structure similarity
        student_controls = student_struct['control_structures']
        standard_controls = standard_struct['control_structures']
        if standard_controls > 0:
            control_sim = 1 - abs(student_controls - standard_controls) / standard_controls
        else:
            control_sim = 1.0 if student_controls == 0 else 0.5
        similarities.append(max(0, control_sim))
        
        # Main function similarity
        main_sim = 1.0 if student_struct['has_main'] == standard_struct['has_main'] else 0.7
        similarities.append(main_sim)
        
        return np.mean(similarities)
    
    def calculate_keyword_similarity(self, code1: str, code2: str) -> float:
        """Calculate programming keyword similarity"""
        words1 = set(re.findall(r'\b[a-zA-Z_][a-zA-Z0-9_]*\b', code1.lower()))
        words2 = set(re.findall(r'\b[a-zA-Z_][a-zA-Z0-9_]*\b', code2.lower()))
        
        # Get programming-related keywords
        keywords1 = words1 & self.python_keywords
        keywords2 = words2 & self.python_keywords
        
        if not keywords1 and not keywords2:
            return 0.5
            
        overlap = len(keywords1 & keywords2)
        union = len(keywords1 | keywords2)
        
        return overlap / union if union > 0 else 0
    
    def calculate_logic_similarity(self, student_struct: Dict, standard_struct: Dict) -> float:
        """Calculate logic flow similarity"""
        student_complexity = student_struct['complexity_score']
        standard_complexity = standard_struct['complexity_score']
        
        if standard_complexity == 0:
            return 1.0 if student_complexity == 0 else 0.5
            
        return 1 - abs(student_complexity - standard_complexity) / standard_complexity
    
    def _get_default_similarity(self):
        """Return default similarity scores"""
        return {
            'semantic_similarity': 0.5,
            'tfidf_similarity': 0.5,
            'structure_similarity': 0.5,
            'keyword_similarity': 0.5,
            'logic_similarity': 0.5,
            'overall_similarity': 0.5
        }
    
    def comprehensive_evaluation(self, student_code: str, standard_code: str, total_marks: int = 10) -> Dict:
        """Perform comprehensive code evaluation"""
        print("🔍 Analyzing code...")
        
        # Calculate similarities
        similarities = self.calculate_similarity(student_code, standard_code)
        
        # Analyze structures
        student_struct = self.analyze_structure(student_code)
        standard_struct = self.analyze_structure(standard_code)
        
        # Calculate detailed scores
        scores = self.calculate_detailed_scores(similarities, student_struct, standard_struct)
        
        # Calculate final marks
        final_marks = self.calculate_final_marks(scores, total_marks)
        
        # Generate comprehensive feedback
        feedback = self.generate_comprehensive_feedback(
            final_marks, total_marks, similarities, scores, 
            student_struct, standard_struct
        )
        
        return {
            'final_marks': round(final_marks, 2),
            'similarity_scores': similarities,
            'detailed_scores': scores,
            'detailed_feedback': feedback,
            'structure_analysis': student_struct,
            'evaluation_method': 'Advanced Semantic & Structural Analysis'
        }
    
    def calculate_detailed_scores(self, similarities: Dict, student_struct: Dict, standard_struct: Dict) -> Dict:
        """Calculate detailed evaluation scores"""
        # Correctness score
        correctness = (similarities['semantic_similarity'] * 0.6 + 
                      similarities['structure_similarity'] * 0.4)
        
        # Structure score
        structure_score = self.evaluate_structure_quality(student_struct, standard_struct)
        
        # Readability score
        readability = self.evaluate_readability(student_struct)
        
        # Efficiency score
        efficiency = self.evaluate_efficiency(student_struct, standard_struct)
        
        return {
            'correctness': round(correctness, 3),
            'structure': round(structure_score, 3),
            'readability': round(readability, 3),
            'efficiency': round(efficiency, 3)
        }
    
    def evaluate_structure_quality(self, student_struct: Dict, standard_struct: Dict) -> float:
        """Evaluate code structure quality"""
        score = 1.0
        
        # Penalize syntax errors
        if student_struct['syntax_errors']:
            score *= 0.7
            
        # Check function implementation
        expected_funcs = len(standard_struct['functions'])
        actual_funcs = len(student_struct['functions'])
        if expected_funcs > 0:
            func_ratio = actual_funcs / expected_funcs
            score *= min(1.0, func_ratio * 1.2)
            
        # Check for main function if expected
        if standard_struct['has_main'] and not student_struct['has_main']:
            score *= 0.8
            
        return min(1.0, score)
    
    def evaluate_readability(self, student_struct: Dict) -> float:
        """Evaluate code readability"""
        score = 1.0
        
        # Reward docstrings
        if student_struct['has_docstrings']:
            score *= 1.1
            
        # Penalize very long functions
        if student_struct['functions']:
            avg_args = np.mean([f['args'] for f in student_struct['functions']])
            if avg_args > 5:
                score *= 0.9
                
        return min(1.0, score)
    
    def evaluate_efficiency(self, student_struct: Dict, standard_struct: Dict) -> float:
        """Evaluate code efficiency"""
        student_complexity = student_struct['complexity_score']
        standard_complexity = standard_struct['complexity_score']
        
        if standard_complexity == 0:
            return 1.0 if student_complexity == 0 else 0.8
            
        complexity_ratio = student_complexity / standard_complexity
        
        if complexity_ratio <= 1.2:
            return 1.0
        elif complexity_ratio <= 1.5:
            return 0.8
        else:
            return 0.6
    
    def calculate_final_marks(self, scores: Dict, total_marks: int) -> float:
        """Calculate final marks based on weighted scores"""
        weighted_score = (
            scores['correctness'] * self.evaluation_criteria['correctness'] +
            scores['structure'] * self.evaluation_criteria['structure'] +
            scores['readability'] * self.evaluation_criteria['readability'] +
            scores['efficiency'] * self.evaluation_criteria['efficiency']
        )
        return weighted_score * total_marks
    
    def generate_comprehensive_feedback(self, final_marks, total_marks, similarities, 
                                     scores, student_struct, standard_struct):
        """Generate professional evaluation feedback"""
        
        # Strength analysis
        strengths = []
        if similarities['semantic_similarity'] > 0.7:
            strengths.append("Good logical alignment with solution")
        if scores['structure'] > 0.8:
            strengths.append("Well-structured code")
        if student_struct['has_docstrings']:
            strengths.append("Good documentation practices")
        if not student_struct['syntax_errors']:
            strengths.append("Syntax error-free")
            
        # Improvement areas
        improvements = []
        if similarities['semantic_similarity'] < 0.6:
            improvements.append("Improve logic alignment with expected solution")
        if scores['structure'] < 0.7:
            improvements.append("Work on code organization and structure")
        if not student_struct['has_main'] and standard_struct['has_main']:
            improvements.append("Add main execution block")
        if student_struct['syntax_errors']:
            improvements.append(f"Fix {len(student_struct['syntax_errors'])} syntax error(s)")
        
        feedback = f"""
PROFESSIONAL CODE EVALUATION REPORT
===================================

OVERALL SCORE: {final_marks:.2f}/{total_marks} ({final_marks/total_marks*100:.1f}%)

DETAILED BREAKDOWN:
-------------------
✓ Correctness: {scores['correctness']:.1%} (Logic and functionality)
✓ Structure:   {scores['structure']:.1%} (Organization and design)
✓ Readability: {scores['readability']:.1%} (Code clarity and documentation)  
✓ Efficiency:  {scores['efficiency']:.1%} (Performance and complexity)

SIMILARITY ANALYSIS:
-------------------
• Semantic Similarity:   {similarities['semantic_similarity']:.1%}
• Structural Similarity: {similarities['structure_similarity']:.1%}
• Overall Similarity:    {similarities['overall_similarity']:.1%}

CODE METRICS:
-------------
• Functions: {len(student_struct['functions'])} implemented
• Classes: {len(student_struct['classes'])} defined
• Control Structures: {student_struct['control_structures']} used
• Lines of Code: {student_struct['lines_of_code']}
• Syntax Errors: {len(student_struct['syntax_errors'])}
• Main Block: {'✅ Present' if student_struct['has_main'] else '❌ Missing'}

STRENGTHS:
----------
{chr(10).join(['• ' + strength for strength in strengths]) if strengths else '• Basic implementation complete'}

AREAS FOR IMPROVEMENT:
----------------------
{chr(10).join(['• ' + improvement for improvement in improvements]) if improvements else '• Good overall implementation'}

RECOMMENDATIONS:
----------------
1. Compare your approach with the standard solution
2. Review code structure and organization
3. Ensure all required functions are implemented
4. Test with different input cases
5. Consider edge cases and error handling

EVALUATION METHOD: Advanced Semantic & Structural Analysis
"""
        return feedback
    
    def extract_code_from_pdf(self, pdf_path: str) -> str:
        """Extract code from PDF file"""
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PdfReader(file)
                code_text = ""
                for page in pdf_reader.pages:
                    text = page.extract_text()
                    if text:
                        code_text += text + "\n"
                return code_text if code_text.strip() else "No text extracted from PDF"
        except Exception as e:
            return f"Error reading PDF: {str(e)}"
    
    def speech_to_code(self) -> str:
        """Convert speech to code using microphone"""
        try:
            with sr.Microphone() as source:
                print("🎤 Adjusting for ambient noise...")
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                print("🎤 Listening for code... Speak now!")
                audio = self.recognizer.listen(source, timeout=15, phrase_time_limit=30)
                print("🔄 Processing speech...")
                code_text = self.recognizer.recognize_google(audio)
                return code_text
        except sr.WaitTimeoutError:
            return "No speech detected within timeout"
        except sr.UnknownValueError:
            return "Could not understand the audio"
        except Exception as e:
            return f"Speech recognition error: {str(e)}"