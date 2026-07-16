from datetime import datetime

from fastapi import HTTPException
from sqlalchemy.orm import Session

from models import Student, Course, Enrollment


def create_enrollment(db: Session, data):
    student = db.query(Student).filter(
        Student.id == data.student_id
    ).first()

    if not student:
        raise HTTPException(404, "Student not found")

    course = db.query(Course).filter(
        Course.id == data.course_id
    ).first()

    if not course:
        raise HTTPException(404, "Course not found")

    if student.status != "ACTIVE":
        raise HTTPException(400, "Student is inactive")

    if course.status != "OPEN":
        raise HTTPException(400, "Course is closed")

    enrollment = db.query(Enrollment).filter(
        Enrollment.student_id == data.student_id,
        Enrollment.course_id == data.course_id
    ).first()

    if enrollment:
        raise HTTPException(400, "Already enrolled")

    total = db.query(Enrollment).filter(
        Enrollment.course_id == data.course_id
    ).count()

    if total >= course.max_students:
        raise HTTPException(400, "Course is full")

    new_enrollment = Enrollment(
        student_id=data.student_id,
        course_id=data.course_id,
        enrolled_at=datetime.now()
    )

    db.add(new_enrollment)
    db.commit()
    db.refresh(new_enrollment)

    return new_enrollment


def get_student_courses(db: Session, student_id: int):
    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if not student:
        raise HTTPException(404, "Student not found")

    courses = []

    for enrollment in student.enrollments:
        courses.append({
            "id": enrollment.course.id,
            "name": enrollment.course.name
        })

    return {
        "student_id": student.id,
        "full_name": student.full_name,
        "courses": courses
    }