# List to store the names of students already entered
existing_students = []

# Function to identify and display the grade
def identify_grade(name, marks):
    # Check if the student name is already in the list
    if name in existing_students:
        print("Student data already exist.")
    
    # Check if marks are outside the 0 to 100 range
    elif marks < 0 or marks > 100:
        print("Invalid marks! Please enter marks between 0 and 100.")
    
    # Identify grade based on the logic
    else:
        existing_students.append(name)  # Save the valid student name
        
        if marks >= 90:
            grade = 'A'
        elif marks >= 80:
            grade = 'B'
        elif marks >= 70:
            grade = 'C'
        elif marks >= 60:
            grade = 'D'
        else:
            grade = 'E'
            
        print("Student Name:", name)
        print("Grade:", grade)

# Loop to continuously ask for user input
while True:
    student_name = input("\nEnter student name (or type 'exit' to stop): ")
    
    # Stop the loop if the user types 'exit'
    if student_name.lower() == 'exit':
        print("Program ended.")
        break
        
    student_marks = int(input("Enter student marks: "))
    
    # Pass the name and marks to the function
    identify_grade(student_name, student_marks)