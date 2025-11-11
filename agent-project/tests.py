from functions.run_python_file import run_python_file

def main():
    # Test 1: Run main.py without args (should print usage)
    result1 = run_python_file("calculator", "main.py")
    print("Result for 'main.py' (no args):")
    print(result1)
    print("\n" + "="*50 + "\n")
    
    # Test 2: Run main.py with calculation
    result2 = run_python_file("calculator", "main.py", ["3 + 5"])
    print("Result for 'main.py' with '3 + 5':")
    print(result2)
    print("\n" + "="*50 + "\n")
    
    # Test 3: Run tests.py
    result3 = run_python_file("calculator", "tests.py")
    print("Result for 'tests.py':")
    print(result3)
    print("\n" + "="*50 + "\n")
    
    # Test 4: Try to run ../main.py (outside working directory - should error)
    result4 = run_python_file("calculator", "../main.py")
    print("Result for '../main.py':")
    print(result4)
    print("\n" + "="*50 + "\n")
    
    # Test 5: Try to run nonexistent.py (should error)
    result5 = run_python_file("calculator", "nonexistent.py")
    print("Result for 'nonexistent.py':")
    print(result5)
    print("\n" + "="*50 + "\n")
    
    # Test 6: Try to run lorem.txt (not a Python file - should error)
    result6 = run_python_file("calculator", "lorem.txt")
    print("Result for 'lorem.txt':")
    print(result6)

if __name__ == "__main__":
    main()