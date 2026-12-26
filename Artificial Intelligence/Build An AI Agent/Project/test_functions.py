from functions.get_file_content import get_file_content
from functions.get_files_info import get_files_info
from functions.run_python_file import run_python_file
from functions.write_file import write_file

print("=== get_files_info ===")
print(get_files_info("calculator", "."))
print(get_files_info("calculator", "../"))

print("\n=== get_file_content ===")
print(get_file_content("calculator", "main.py"))
print(get_file_content("calculator", "/etc/passwd"))
print(get_file_content("calculator", "does_not_exist.py"))

print("\n=== write_file ===")
print(write_file("calculator", "../outside.txt", "nope"))
print(write_file("calculator", "pkg", "nope"))

print("\n=== run_python_file ===")
print(run_python_file("calculator", "main.py", ["3 + 5"]))
print(run_python_file("calculator", "../main.py"))
print(run_python_file("calculator", "nonexistent.py"))
