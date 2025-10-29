import csv
import os
from datetime import datetime
import re

class StudentRecordError(Exception):
    """Base exception for student record errors."""
    pass

class InvalidNameError(StudentRecordError):
    """Exception for invalid student names."""
    pass

class InvalidAgeError(StudentRecordError):
    """Exception for invalid ages."""
    pass

class InvalidGradeError(StudentRecordError):
    """Exception for invalid grades."""
    pass

class Student:
    def __init__(self, name, age, grade, student_id=None, email="", phone="", course=""):
        self.student_id = student_id or self._generate_student_id()
        self.name = name
        self.age = age
        self.grade = grade
        self.email = email
        self.phone = phone
        self.course = course
        self.created_at = datetime.now()
    
    def _generate_student_id(self):
        """Generate a unique student ID."""
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        return f"STU{timestamp}"
    
    def to_list(self):
        """Convert student to list for CSV writing."""
        return [
            self.student_id,
            self.name,
            self.age,
            self.grade,
            self.email,
            self.phone,
            self.course,
            self.created_at.isoformat()
        ]
    
    @classmethod
    def from_list(cls, data):
        """Create student from CSV data list."""
        student = cls(
            student_id=data[0],
            name=data[1],
            age=int(data[2]),
            grade=data[3],
            email=data[4],
            phone=data[5],
            course=data[6]
        )
        student.created_at = datetime.fromisoformat(data[7])
        return student
    
    def __str__(self):
        return f"{self.student_id}: {self.name} (Age: {self.age}, Grade: {self.grade}, Course: {self.course})"

class StudentRecordManager:
    def __init__(self, filename="students.csv"):
        self.filename = filename
        self.fieldnames = ["student_id", "name", "age", "grade", "email", "phone", "course", "created_at"]
        self._initialize_csv()
    
    def _initialize_csv(self):
        """Initialize CSV file with headers if it doesn't exist."""
        try:
            if not os.path.exists(self.filename):
                with open(self.filename, 'w', newline='', encoding='utf-8') as file:
                    writer = csv.writer(file)
                    writer.writerow(self.fieldnames)
                print(f"📁 Created new student database: {self.filename}")
            else:
                print(f"✅ Loaded existing student database: {self.filename}")
        except IOError as e:
            print(f"❌ Error initializing CSV file: {e}")
    
    def _validate_name(self, name):
        """Validate student name."""
        if not name or not name.strip():
            raise InvalidNameError("Student name cannot be empty.")
        
        name = name.strip()
        if len(name) < 2:
            raise InvalidNameError("Name must be at least 2 characters long.")
        
        if not re.match(r'^[A-Za-z\s\-\'\.]+$', name):
            raise InvalidNameError("Name can only contain letters, spaces, hyphens, apostrophes, and periods.")
        
        return name.title()
    
    def _validate_age(self, age):
        """Validate student age."""
        try:
            age = int(age)
        except ValueError:
            raise InvalidAgeError("Age must be a valid number.")
        
        if age < 5 or age > 100:
            raise InvalidAgeError("Age must be between 5 and 100 years.")
        
        return age
    
    def _validate_grade(self, grade):
        """Validate student grade."""
        valid_grades = ['A+', 'A', 'A-', 'B+', 'B', 'B-', 'C+', 'C', 'C-', 'D', 'F']
        if grade.upper() not in valid_grades:
            raise InvalidGradeError(f"Grade must be one of: {', '.join(valid_grades)}")
        
        return grade.upper()
    
    def _validate_email(self, email):
        """Validate email format."""
        if email and not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
            raise ValueError("Invalid email format.")
        return email
    
    def _validate_phone(self, phone):
        """Validate phone number format."""
        if phone and not re.match(r'^[\d\s\-\+\(\)]{10,15}$', phone):
            raise ValueError("Invalid phone number format.")
        return phone
    
    def add_student(self):
        """Add a new student to the CSV file with comprehensive validation."""
        try:
            print("\n➕ ADD NEW STUDENT")
            print("-" * 40)
            
            # Get and validate student data
            name = self._validate_name(input("Enter student name: "))
            age = self._validate_age(input("Enter student age (5-100): "))
            grade = self._validate_grade(input("Enter student grade (A+, A, A-, B+, B, B-, C+, C, C-, D, F): "))
            
            email = ""
            phone = ""
            course = ""
            
            # Optional fields
            email_input = input("Enter email (optional): ").strip()
            if email_input:
                email = self._validate_email(email_input)
            
            phone_input = input("Enter phone number (optional): ").strip()
            if phone_input:
                phone = self._validate_phone(phone_input)
            
            course = input("Enter course (optional): ").strip()
            
            # Create student object
            student = Student(name, age, grade, email=email, phone=phone, course=course)
            
            # Write to CSV
            with open(self.filename, 'a', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(student.to_list())
            
            print(f"✅ Student '{name}' added successfully! ID: {student.student_id}")
            return True
            
        except (InvalidNameError, InvalidAgeError, InvalidGradeError, ValueError) as e:
            print(f"❌ Validation Error: {e}")
            return False
        except IOError as e:
            print(f"❌ File Error: Could not save student record: {e}")
            return False
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            return False
    
    def view_students(self, filter_course=None, sort_by="name"):
        """Display all students with filtering and sorting options."""
        try:
            with open(self.filename, 'r', newline='', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                students = [Student.from_list([row[field] for field in self.fieldnames]) for row in reader]
            
            if not students:
                print("\n📭 No student records found.")
                return
            
            # Apply filters
            if filter_course and filter_course != "All":
                students = [s for s in students if s.course and filter_course.lower() in s.course.lower()]
            
            # Apply sorting
            if sort_by == "name":
                students.sort(key=lambda x: x.name)
            elif sort_by == "age":
                students.sort(key=lambda x: x.age)
            elif sort_by == "grade":
                grade_order = {'A+': 0, 'A': 1, 'A-': 2, 'B+': 3, 'B': 4, 'B-': 5, 
                              'C+': 6, 'C': 7, 'C-': 8, 'D': 9, 'F': 10}
                students.sort(key=lambda x: grade_order.get(x.grade, 11))
            elif sort_by == "course":
                students.sort(key=lambda x: x.course or "")
            
            # Display students
            print(f"\n📋 STUDENT RECORDS ({len(students)} students)")
            print("=" * 100)
            print(f"{'ID':<12} {'Name':<20} {'Age':<4} {'Grade':<4} {'Course':<20} {'Email':<25} {'Phone':<15}")
            print("-" * 100)
            
            for student in students:
                print(f"{student.student_id:<12} {student.name:<20} {student.age:<4} {student.grade:<4} "
                      f"{student.course[:18]:<20} {student.email[:23]:<25} {student.phone:<15}")
            
            # Statistics
            total = len(students)
            grade_count = {}
            course_count = {}
            
            for student in students:
                grade_count[student.grade] = grade_count.get(student.grade, 0) + 1
                if student.course:
                    course_count[student.course] = course_count.get(student.course, 0) + 1
            
            print("-" * 100)
            print(f"📊 Statistics: Total: {total} | Grades: {', '.join([f'{k}:{v}' for k, v in grade_count.items()])}")
            if course_count:
                print(f"📚 Courses: {', '.join([f'{k}:{v}' for k, v in course_count.items()])}")
            
        except FileNotFoundError:
            print("\n❌ No student records found. Please add students first.")
        except IOError as e:
            print(f"❌ Error reading student records: {e}")
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
    
    def search_student(self):
        """Search for students by various criteria."""
        try:
            print("\n🔍 SEARCH STUDENTS")
            print("1. Search by Name")
            print("2. Search by ID")
            print("3. Search by Course")
            print("4. Search by Grade")
            
            search_choice = input("Choose search option (1-4): ").strip()
            
            if search_choice == '1':
                search_term = input("Enter student name to search: ").strip().lower()
                field = 'name'
            elif search_choice == '2':
                search_term = input("Enter student ID to search: ").strip().lower()
                field = 'student_id'
            elif search_choice == '3':
                search_term = input("Enter course to search: ").strip().lower()
                field = 'course'
            elif search_choice == '4':
                search_term = input("Enter grade to search (A+, A, B, etc.): ").strip().upper()
                field = 'grade'
            else:
                print("❌ Invalid search option.")
                return
            
            with open(self.filename, 'r', newline='', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                found_students = []
                
                for row in reader:
                    student = Student.from_list([row[field] for field in self.fieldnames])
                    field_value = getattr(student, field, "").lower() if field != 'grade' else getattr(student, field, "")
                    
                    if search_term in str(field_value).lower():
                        found_students.append(student)
            
            if found_students:
                print(f"\n✅ Found {len(found_students)} matching student(s):")
                print("=" * 80)
                for student in found_students:
                    print(f"🎓 {student}")
            else:
                print("❌ No students found matching your search criteria.")
                
        except FileNotFoundError:
            print("❌ No student records found.")
        except IOError as e:
            print(f"❌ Error searching student records: {e}")
        except Exception as e:
            print(f"❌ Unexpected error during search: {e}")
    
    def update_student(self):
        """Update an existing student's record."""
        try:
            student_id = input("Enter student ID to update: ").strip()
            
            with open(self.filename, 'r', newline='', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                students = [row for row in reader]
            
            student_found = None
            for student in students:
                if student['student_id'] == student_id:
                    student_found = student
                    break
            
            if not student_found:
                print("❌ Student not found!")
                return
            
            print(f"\n📝 Updating record for: {student_found['name']}")
            print("Leave field blank to keep current value.")
            
            # Get updated values
            new_name = input(f"Name [{student_found['name']}]: ").strip()
            new_age = input(f"Age [{student_found['age']}]: ").strip()
            new_grade = input(f"Grade [{student_found['grade']}]: ").strip()
            new_email = input(f"Email [{student_found['email']}]: ").strip()
            new_phone = input(f"Phone [{student_found['phone']}]: ").strip()
            new_course = input(f"Course [{student_found['course']}]: ").strip()
            
            # Update fields if new values provided
            if new_name:
                student_found['name'] = self._validate_name(new_name)
            if new_age:
                student_found['age'] = self._validate_age(new_age)
            if new_grade:
                student_found['grade'] = self._validate_grade(new_grade)
            if new_email:
                student_found['email'] = self._validate_email(new_email)
            if new_phone:
                student_found['phone'] = self._validate_phone(new_phone)
            if new_course:
                student_found['course'] = new_course
            
            # Write updated data back to file
            with open(self.filename, 'w', newline='', encoding='utf-8') as file:
                writer = csv.DictWriter(file, fieldnames=self.fieldnames)
                writer.writeheader()
                writer.writerows(students)
            
            print("✅ Student record updated successfully!")
            
        except FileNotFoundError:
            print("❌ No student records found.")
        except (InvalidNameError, InvalidAgeError, InvalidGradeError, ValueError) as e:
            print(f"❌ Validation Error: {e}")
        except IOError as e:
            print(f"❌ File Error: {e}")
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
    
    def get_statistics(self):
        """Display comprehensive statistics about students."""
        try:
            with open(self.filename, 'r', newline='', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                students = [Student.from_list([row[field] for field in self.fieldnames]) for row in reader]
            
            if not students:
                print("❌ No student records available for statistics.")
                return
            
            total = len(students)
            avg_age = sum(student.age for student in students) / total
            
            grade_distribution = {}
            course_distribution = {}
            
            for student in students:
                grade_distribution[student.grade] = grade_distribution.get(student.grade, 0) + 1
                if student.course:
                    course_distribution[student.course] = course_distribution.get(student.course, 0) + 1
            
            print(f"\n📊 STUDENT DATABASE STATISTICS")
            print("=" * 50)
            print(f"Total Students: {total}")
            print(f"Average Age: {avg_age:.1f} years")
            print(f"\nGrade Distribution:")
            for grade, count in sorted(grade_distribution.items()):
                percentage = (count / total) * 100
                print(f"  {grade}: {count} students ({percentage:.1f}%)")
            
            if course_distribution:
                print(f"\nCourse Distribution:")
                for course, count in sorted(course_distribution.items()):
                    percentage = (count / total) * 100
                    print(f"  {course}: {count} students ({percentage:.1f}%)")
            
            print("=" * 50)
            
        except FileNotFoundError:
            print("❌ No student records found.")
        except IOError as e:
            print(f"❌ Error reading records: {e}")
        except Exception as e:
            print(f"❌ Unexpected error: {e}")

def get_valid_choice(prompt, valid_range):
    """Safely get and validate user choice."""
    while True:
        try:
            choice = input(prompt).strip()
            if choice.isdigit() and int(choice) in valid_range:
                return int(choice)
            else:
                print(f"❌ Please enter a number between {min(valid_range)} and {max(valid_range)}.")
        except KeyboardInterrupt:
            print("\n\nOperation cancelled.")
            return None

def main():
    manager = StudentRecordManager()
    
    print("🎓 WELCOME TO STUDENT RECORD MANAGER")
    print("=" * 50)
    
    while True:
        print("\n📱 MAIN MENU:")
        print("1. ➕ Add New Student")
        print("2. 📋 View All Students")
        print("3. 🔍 Search Students")
        print("4. ✏️  Update Student Record")
        print("5. 📊 View Statistics")
        print("6. 🚪 Exit")
        print("-" * 30)
        
        choice = get_valid_choice("Enter your choice (1-6): ", range(1, 7))
        
        if choice == 1:
            manager.add_student()
        
        elif choice == 2:
            print("\n🔧 VIEW OPTIONS:")
            print("1. View All")
            print("2. Sort by Name")
            print("3. Sort by Age")
            print("4. Sort by Grade")
            print("5. Sort by Course")
            
            view_choice = get_valid_choice("Choose view option (1-5): ", range(1, 6))
            
            sort_options = {1: "name", 2: "name", 3: "age", 4: "grade", 5: "course"}
            manager.view_students(sort_by=sort_options.get(view_choice, "name"))
        
        elif choice == 3:
            manager.search_student()
        
        elif choice == 4:
            manager.update_student()
        
        elif choice == 5:
            manager.get_statistics()
        
        elif choice == 6:
            print("\n🙏 Thank you for using Student Record Manager!")
            print("Goodbye! 👋")
            break

# Create sample data for testing
def create_sample_data():
    """Create sample student records for testing."""
    manager = StudentRecordManager()
    
    sample_students = [
        ("John Smith", 20, "A", "Computer Science", "john.smith@email.com", "123-456-7890"),
        ("Emma Johnson", 22, "B+", "Mathematics", "emma.j@email.com", "123-456-7891"),
        ("Michael Brown", 21, "A-", "Physics", "michael.b@email.com", "123-456-7892"),
        ("Sarah Davis", 19, "C+", "Computer Science", "sarah.d@email.com", "123-456-7893"),
        ("David Wilson", 23, "B", "Mathematics", "david.w@email.com", "123-456-7894"),
    ]
    
    for name, age, grade, course, email, phone in sample_students:
        student = Student(name, age, grade, email=email, phone=phone, course=course)
        with open(manager.filename, 'a', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(student.to_list())
    
    print("✅ Sample data created successfully!")

if __name__ == "__main__":
    # Uncomment the line below to create sample data
    # create_sample_data()
    
    main()