import re

from django import forms
from django.core.exceptions import ValidationError
from .models import Student, Teacher


def next_formatted_id(model, field_name, prefix):
    highest_number = 0
    pattern = re.compile(rf'{re.escape(prefix)}(\d{{3,}})')
    for value in model.objects.values_list(field_name, flat=True):
        match = pattern.fullmatch(value or '')
        if match:
            highest_number = max(highest_number, int(match.group(1)))
    return f'{prefix}{highest_number + 1:03d}'


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = [
            'first_name',
            'middle_name',
            'last_name',
            'age',
            'course',
            'email',
            'year_level',
            'student_id',
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['middle_name'].label = 'Middle name / initial'
        self.fields['middle_name'].help_text = 'Optional; up to 2 characters.'
        self.fields['age'].widget.attrs['min'] = 1
        self.fields['year_level'].widget.attrs['min'] = 1
        self.fields['student_id'].widget.attrs.update({
            'placeholder': 'e.g. 23-SC-S001',
            'pattern': r'23-SC-S\d{3,}',
        })
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'
        if not self.instance.pk and not self.initial.get('student_id'):
            self.initial['student_id'] = next_formatted_id(
                Student,
                'student_id',
                '23-SC-S',
            )

    def clean_course(self):
        return self.cleaned_data['course'].strip()

    def clean_student_id(self):
        student_id = self.cleaned_data['student_id'].strip().upper()
        if not re.fullmatch(r'23-SC-S\d{3,}', student_id):
            raise ValidationError('Use the format 23-SC-S001 for the Student ID.')
        return student_id


class TeacherForm(forms.ModelForm):
    class Meta:
        model = Teacher
        fields = [
            'first_name',
            'middle_name',
            'last_name',
            'employee_id',
            'email',
            'department',
            'specialization',
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['middle_name'].label = 'Middle name / initial'
        self.fields['middle_name'].help_text = 'Optional; up to 2 characters.'
        self.fields['employee_id'].label = 'Employee ID'
        self.fields['employee_id'].widget.attrs.update({
            'placeholder': 'e.g. 23-SC-E001',
            'pattern': r'23-SC-E\d{3,}',
        })
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'
        if not self.instance.pk and not self.initial.get('employee_id'):
            self.initial['employee_id'] = next_formatted_id(
                Teacher,
                'employee_id',
                '23-SC-E',
            )

    def clean_employee_id(self):
        employee_id = self.cleaned_data['employee_id'].strip().upper()
        if not re.fullmatch(r'23-SC-E\d{3,}', employee_id):
            raise ValidationError('Use the format 23-SC-E001 for the Employee ID.')
        return employee_id