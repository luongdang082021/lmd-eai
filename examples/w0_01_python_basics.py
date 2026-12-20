"""Tuần 0 - Python cơ bản. Chạy: python w0_01_python_basics.py"""

name = "Lan"
age = 25
print(f"{name} {age} tuổi")

score = 7
if score >= 8:
    print("Giỏi")
elif score >= 5:
    print("Đạt")
else:
    print("Chưa đạt")

skills = ["Python", "API", "RAG"]
skills.append("Agent")
for i, skill in enumerate(skills):
    print(i, skill)
print("Phần tử cuối:", skills[-1], "| số phần tử:", len(skills))

task = {"id": 1, "title": "Học Python", "done": False}
task["done"] = True
print(task, "| owner:", task.get("owner"))

tasks = [{"id": 1, "title": "A", "done": True}, {"id": 2, "title": "B", "done": False}]
print("Chưa xong:", [t["title"] for t in tasks if not t["done"]])


def average(numbers):
    if not numbers:
        return 0
    return sum(numbers) / len(numbers)


print("Trung bình:", average([6, 8, 10]))

try:
    int("abc")
except ValueError:
    print("Không đổi được 'abc' thành số, dùng giá trị mặc định 0")
