from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.http import HttpResponse
from .models import Student, Teacher
from .forms import StudentForm, TeacherForm


def student_create(request):
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Student added successfully.')
            return redirect('student_list')
    else:
        form = StudentForm()
    return render(
        request, 
        'students/student_form.html', 
        {'form': form}
    )

def student_update(request, pk):
    student = get_object_or_404(Student, pk=pk)

    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, 'Student updated successfully.')
            return redirect('student_list')
    else:
        form = StudentForm(instance=student)

    return render(
        request,
        'students/student_form.html',
        {'form': form}
    )

def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)

    if request.method == 'POST':
        student.delete()
        messages.success(request, 'Student deleted successfully.')
        return redirect('student_list')

    return render(
        request,
        'students/student_confirm_delete.html',
        {'student': student}
    )

def home(request):
    return HttpResponse("Welcome to the Home Page!")

def about(request):
    return HttpResponse ("This is the About Page.")

def student_list(request):
    students = Student.objects.all().order_by('pk')
    course = request.GET.get('course', '').strip()
    query = request.GET.get('q', '').strip()
    if course:
        students = students.filter(course=course)
    if query:
        students = students.filter(
            Q(first_name__icontains=query)
            | Q(middle_name__icontains=query)
            | Q(last_name__icontains=query)
            | Q(student_id__icontains=query)
            | Q(email__icontains=query)
            | Q(course__icontains=query)
        )

    total_count = students.count()
    page_obj = Paginator(students, 10).get_page(request.GET.get('page'))
    courses = Student.objects.order_by('course').values_list(
        'course', flat=True
    ).distinct()
    return render(
        request,
        'students/student_list.html',
        {
            'students': page_obj.object_list,
            'page_obj': page_obj,
            'total_count': total_count,
            'courses': courses,
            'selected_course': course,
            'search_query': query,
        }
    )


def teacher_list(request):
    teachers = Teacher.objects.all().order_by('employee_id')
    department = request.GET.get('department', '').strip()
    if department:
        teachers = teachers.filter(department=department)

    total_count = teachers.count()
    page_obj = Paginator(teachers, 10).get_page(request.GET.get('page'))
    departments = Teacher.objects.order_by('department').values_list(
        'department', flat=True
    ).distinct()
    return render(
        request,
        'students/teacher_list.html',
        {
            'teachers': page_obj.object_list,
            'page_obj': page_obj,
            'total_count': total_count,
            'departments': departments,
            'selected_department': department,
        },
    )


def teacher_create(request):
    if request.method == 'POST':
        form = TeacherForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Teacher added successfully.')
            return redirect('teacher_list')
    else:
        form = TeacherForm()
    return render(request, 'students/teacher_form.html', {'form': form})


def teacher_update(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    if request.method == 'POST':
        form = TeacherForm(request.POST, instance=teacher)
        if form.is_valid():
            form.save()
            messages.success(request, 'Teacher updated successfully.')
            return redirect('teacher_list')
    else:
        form = TeacherForm(instance=teacher)
    return render(request, 'students/teacher_form.html', {'form': form})


def teacher_delete(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    if request.method == 'POST':
        teacher.delete()
        messages.success(request, 'Teacher deleted successfully.')
        return redirect('teacher_list')
    return render(
        request,
        'students/teacher_confirm_delete.html',
        {'teacher': teacher},
    )
