#!/usr/bin/env python3
"""
Automated Code Evaluation System
A system for automatically evaluating student code against standard solutions
using semantic and structural analysis.
"""

import os
import sys

# Add the src directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.join(current_dir, 'src')
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

try:
    from interface import CodeEvaluationInterface
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("💡 Make sure you're running from the root directory and all files are in place.")
    sys.exit(1)

def main():
    """Main function to run the application"""
    try:
        print("🚀 Starting Automated Code Evaluation System...")
        print("📦 Initializing components...")
        
        interface = CodeEvaluationInterface()
        interface.run()
        
    except KeyboardInterrupt:
        print("\n\n👋 Program interrupted by user. Goodbye!")
    except Exception as e:
        print(f"\n❌ An error occurred: {e}")
        print("Please check your installation and try again.")
        print("Make sure you have installed all required packages:")
        print("pip install -r requirements.txt")

if __name__ == "__main__":
    main()